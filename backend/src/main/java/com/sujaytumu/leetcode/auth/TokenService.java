package com.sujaytumu.leetcode.auth;

import com.sujaytumu.leetcode.config.AppProperties;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.Instant;
import java.util.Base64;
import java.util.Optional;
import java.util.UUID;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Stateless login tokens: {@code base64url(accountId.clientId.tokenVersion.expiryEpoch).base64url(hmacSha256)}.
 * No dependency needed; the signature covers the whole payload.
 */
@Component
public class TokenService {

    private static final Logger log = LoggerFactory.getLogger(TokenService.class);
    private static final String HMAC = "HmacSHA256";

    public record Claims(long accountId, UUID clientId, int version) {}

    private final byte[] key;
    private final long ttlSeconds;

    public TokenService(AppProperties properties) {
        String secret = properties.auth().secret();
        if (secret != null && secret.length() >= 32) {
            this.key = secret.getBytes(StandardCharsets.UTF_8);
        } else {
            byte[] stable = stableFallbackKey();
            if (stable != null) {
                this.key = stable;
                log.warn("AUTH_SECRET is not set: signing logins with a key derived from the database settings so they survive restarts. Set AUTH_SECRET (32+ random chars) for a dedicated key.");
            } else {
                byte[] saved = localKeyFile();
                if (saved != null) {
                    this.key = saved;
                    log.info("AUTH_SECRET is not set: using a signing key stored next to the local database so logins survive restarts.");
                } else {
                    byte[] random = new byte[32];
                    new SecureRandom().nextBytes(random);
                    this.key = random;
                    log.warn("AUTH_SECRET is not set (or shorter than 32 chars): login tokens will be invalid after a restart.");
                }
            }
        }
        this.ttlSeconds = Math.max(1, properties.auth().tokenDays()) * 86_400L;
    }

    /**
     * A key that stays the same across restarts without any extra setup: a hash of the database connection settings
     * (the password is a secret only the deployment knows). Null on a local setup with no DB_PASSWORD.
     */
    private static byte[] stableFallbackKey() {
        String password = System.getenv("DB_PASSWORD");
        if (password == null || password.isBlank()) {
            return null;
        }
        String material = "lc-auth-v1|" + System.getenv("DB_URL") + "|" + System.getenv("DB_USER") + "|" + password;
        try {
            return MessageDigest.getInstance("SHA-256").digest(material.getBytes(StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException e) {
            return null;
        }
    }

    /**
     * Local runs have no DB_PASSWORD to derive a key from, and a random key per start logs everybody out on every
     * restart. So generate one once and keep it in the data folder (next to the file database). Null if that fails.
     */
    private static byte[] localKeyFile() {
        try {
            String dir = System.getenv("LEETCODE_DATA_DIR");
            java.nio.file.Path file = java.nio.file.Path.of(dir == null || dir.isBlank() ? "./data" : dir, "auth.key");
            if (java.nio.file.Files.isRegularFile(file)) {
                byte[] existing = java.nio.file.Files.readAllBytes(file);
                if (existing.length >= 32) {
                    return existing;
                }
            }
            byte[] fresh = new byte[32];
            new SecureRandom().nextBytes(fresh);
            java.nio.file.Files.createDirectories(file.toAbsolutePath().getParent());
            java.nio.file.Files.write(file, fresh);
            return fresh;
        } catch (java.io.IOException | RuntimeException e) {
            return null;
        }
    }

    public String issue(Account account) {
        long expiry = Instant.now().getEpochSecond() + ttlSeconds;
        String payload = account.getId() + "." + account.getClientId() + "." + account.getTokenVersion() + "." + expiry;
        Base64.Encoder b64 = Base64.getUrlEncoder().withoutPadding();
        String body = b64.encodeToString(payload.getBytes(StandardCharsets.UTF_8));
        return body + "." + b64.encodeToString(sign(body));
    }

    public Optional<Claims> verify(String token) {
        try {
            int dot = token.indexOf('.');
            if (dot <= 0 || dot == token.length() - 1) {
                return Optional.empty();
            }
            String body = token.substring(0, dot);
            byte[] given = Base64.getUrlDecoder().decode(token.substring(dot + 1));
            if (!MessageDigest.isEqual(given, sign(body))) {
                return Optional.empty();
            }
            String[] f = new String(Base64.getUrlDecoder().decode(body), StandardCharsets.UTF_8).split("\\.");
            if (f.length != 4 || Long.parseLong(f[3]) < Instant.now().getEpochSecond()) {
                return Optional.empty();
            }
            return Optional.of(new Claims(Long.parseLong(f[0]), UUID.fromString(f[1]), Integer.parseInt(f[2])));
        } catch (IllegalArgumentException e) {
            return Optional.empty();
        }
    }

    /** Signed, non-expiring token for the one-click unsubscribe link in daily emails. */
    public String unsubscribeToken(long accountId) {
        Base64.Encoder b64 = Base64.getUrlEncoder().withoutPadding();
        String body = b64.encodeToString(("unsub:" + accountId).getBytes(StandardCharsets.UTF_8));
        return body + "." + b64.encodeToString(sign(body));
    }

    /** The account id inside a valid unsubscribe token, if the signature checks out. */
    public java.util.OptionalLong verifyUnsubscribe(String token) {
        try {
            int dot = token == null ? -1 : token.indexOf('.');
            if (dot <= 0 || dot == token.length() - 1) {
                return java.util.OptionalLong.empty();
            }
            String body = token.substring(0, dot);
            byte[] given = Base64.getUrlDecoder().decode(token.substring(dot + 1));
            if (!MessageDigest.isEqual(given, sign(body))) {
                return java.util.OptionalLong.empty();
            }
            String plain = new String(Base64.getUrlDecoder().decode(body), StandardCharsets.UTF_8);
            return plain.startsWith("unsub:") ? java.util.OptionalLong.of(Long.parseLong(plain.substring(6))) : java.util.OptionalLong.empty();
        } catch (IllegalArgumentException e) {
            return java.util.OptionalLong.empty();
        }
    }

    private byte[] sign(String body) {
        try {
            Mac mac = Mac.getInstance(HMAC);
            mac.init(new SecretKeySpec(key, HMAC));
            return mac.doFinal(body.getBytes(StandardCharsets.UTF_8));
        } catch (java.security.GeneralSecurityException e) {
            throw new IllegalStateException("HMAC unavailable", e);
        }
    }
}
