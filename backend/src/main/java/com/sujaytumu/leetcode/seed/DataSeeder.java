package com.sujaytumu.leetcode.seed;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sujaytumu.leetcode.config.AppProperties;
import com.sujaytumu.leetcode.problem.Difficulty;
import com.sujaytumu.leetcode.problem.Problem;
import com.sujaytumu.leetcode.problem.ProblemRepository;
import com.sujaytumu.leetcode.problem.TestCase;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/**
 * Loads classpath:seed/problems.json on startup. Only inserts problems whose slug does not exist yet,
 * so it is safe to run against a populated database and never overwrites edited content (only the study-path
 * position, {@code order}, is refreshed on existing rows).
 * The file is produced by backend/tools/generate_seed.py.
 */
@Component
public class DataSeeder implements ApplicationRunner {

    private static final Logger log = LoggerFactory.getLogger(DataSeeder.class);

    /** The test_cases columns hold 50,000 characters; a longer value aborts the whole seed (and the server start). */
    private static final int MAX_CASE_CHARS = 50_000;

    record SeedTestCase(String input, String expectedOutput, boolean sample) {}

    record SeedProblem(
            String slug,
            String title,
            Difficulty difficulty,
            List<String> tags,
            String description,
            Map<String, String> starterCode,
            List<SeedTestCase> testCases,
            Integer order) {}

    private static final Set<String> SHEET_TAGS = Set.of("striver-sde", "striver-a2z", "magic-50");

    private final ProblemRepository problems;
    private final ObjectMapper objectMapper;
    private final AppProperties properties;

    public DataSeeder(ProblemRepository problems, ObjectMapper objectMapper, AppProperties properties) {
        this.problems = problems;
        this.objectMapper = objectMapper;
        this.properties = properties;
    }

    @Override
    @Transactional
    public void run(ApplicationArguments args) throws IOException {
        if (!properties.seed().enabled()) {
            log.info("Seeding disabled");
            return;
        }

        List<SeedProblem> seed;
        try (InputStream in = new ClassPathResource("seed/problems.json").getInputStream()) {
            seed = objectMapper.readValue(in, new TypeReference<>() {});
        }

        // What is already stored, read with two small queries. (Loading each existing problem one by one, with all its
        // test cases, cost hundreds of database round trips on every cold start.)
        Map<String, Integer> storedOrder = new HashMap<>();
        for (Object[] row : problems.findAllSlugsAndOrders()) {
            storedOrder.put((String) row[0], (Integer) row[1]);
        }
        Map<String, Set<String>> storedTags = new HashMap<>();
        for (Object[] row : problems.findAllSlugTagPairs()) {
            storedTags.computeIfAbsent((String) row[0], slug -> new LinkedHashSet<>()).add((String) row[1]);
        }

        int inserted = 0;
        for (SeedProblem item : seed) {
            if (storedOrder.containsKey(item.slug())) {
                // Content is never overwritten, but the study-path position and the tags (which hold the Striver sheet
                // memberships) are kept in step with the seed file.
                if (item.order() != null && !item.order().equals(storedOrder.get(item.slug()))) {
                    problems.updateSortOrder(item.slug(), item.order());
                }
                Set<String> wantedTags = new LinkedHashSet<>(item.tags());
                if (!wantedTags.equals(storedTags.getOrDefault(item.slug(), Set.of()))) {
                    problems.findLightBySlug(item.slug()).ifPresent(existing -> existing.setTags(wantedTags));
                }
                continue;
            }
            Problem problem = new Problem(item.slug(), item.title(), item.difficulty(), item.description());
            problem.setTags(new LinkedHashSet<>(item.tags()));
            problem.setStarterCode(item.starterCode());
            problem.setSortOrder(item.order());
            int position = 0;
            for (SeedTestCase tc : item.testCases()) {
                if (tc.input().length() > MAX_CASE_CHARS || tc.expectedOutput().length() > MAX_CASE_CHARS) {
                    log.warn("Skipping an oversized test case of {} (input {} / output {} chars)", item.slug(),
                            tc.input().length(), tc.expectedOutput().length());
                    continue;
                }
                problem.addTestCase(new TestCase(position++, tc.input(), tc.expectedOutput(), tc.sample()));
            }
            problems.save(problem);
            inserted++;
        }
        // Problems that were dropped from the seed (merged duplicates) stay in an existing database, so they would keep
        // inflating the sheet counts. Take them off the sheets; nothing is deleted.
        Set<String> seededSlugs = new HashSet<>();
        for (SeedProblem item : seed) seededSlugs.add(item.slug());
        for (String slug : storedOrder.keySet()) {
            if (seededSlugs.contains(slug)) continue;
            Set<String> stored = storedTags.getOrDefault(slug, Set.of());
            if (stored.stream().noneMatch(SHEET_TAGS::contains)) continue;
            Set<String> kept = new LinkedHashSet<>(stored);
            kept.removeAll(SHEET_TAGS);
            problems.findLightBySlug(slug).ifPresent(existing -> existing.setTags(kept));
        }
        log.info("Seeded {} new problem(s); {} total", inserted, problems.count());
    }
}
