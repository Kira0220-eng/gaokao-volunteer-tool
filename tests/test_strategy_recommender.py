import unittest

from backend.data_store import OFFICIAL_REFERENCE_PROGRAMS
from backend.recommender import recommend_choices, strategy_for_risk_preference


PHYSICS = "\u7269\u7406"
CHEMISTRY = "\u5316\u5b66"
BIOLOGY = "\u751f\u7269"
ZHEJIANG = "\u6d59\u6c5f"
COMPUTER_CATEGORY = "\u5de5\u5b66"
CS_MAJOR = "\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f"
AI_MAJOR = "\u4eba\u5de5\u667a\u80fd"
SOFTWARE_MAJOR = "\u8f6f\u4ef6\u5de5\u7a0b"
HDU = "\u676d\u5dde\u7535\u5b50\u79d1\u6280\u5927\u5b66"
OCEAN = "\u6d59\u6c5f\u6d77\u6d0b\u5927\u5b66"


def _program(name: str, major: str, score: int, rank: int, index: int) -> dict:
    return {
        "university": name,
        "major": major,
        "city": "\u676d\u5dde",
        "province": ZHEJIANG,
        "school_province": ZHEJIANG,
        "required_subjects": f"{PHYSICS},{CHEMISTRY}",
        "subject": f"{PHYSICS},{CHEMISTRY}",
        "major_category": COMPUTER_CATEGORY,
        "major_tags": f"{COMPUTER_CATEGORY},{major}",
        "school_type": "\u516c\u529e",
        "cooperation": "\u5426",
        "min_score": score,
        "min_rank": rank,
        "year": 2025,
        "source": "test",
        "source_key": "test",
        "source_url": "https://example.com",
        "source_title": "test",
        "source_file": "",
        "source_status": "official_verified",
        "source_excerpt": "test",
        "verify_required": 1,
        "_index": index,
    }


def _enough_computer_programs(user_score: int = 655) -> list[dict]:
    specs = [
        (16, 12),
        (11, 12),
        (6, 12),
        (2, 12),
        (-2, 35),
        (-7, 35),
        (-12, 25),
        (-18, 12),
        (-22, 12),
        (-27, 12),
        (-32, 12),
    ]
    rows = []
    index = 1
    majors = [CS_MAJOR, AI_MAJOR, SOFTWARE_MAJOR]
    for gap, count in specs:
        for offset in range(count):
            rows.append(
                _program(
                    f"\u6d4b\u8bd5\u5927\u5b66{index}",
                    majors[index % len(majors)],
                    user_score + gap,
                    5000 + index,
                    index,
                )
            )
            index += 1
    return rows


def _same_tier_stable_programs(user_score: int = 655) -> list[dict]:
    return [
        _program(
            f"\u540c\u6863\u5019\u9009\u5927\u5b66{index}",
            CS_MAJOR,
            user_score - 2,
            6000 + index,
            index,
        )
        for index in range(1, 91)
    ]


def _programs_with_missing_aspire_bands(user_score: int = 634) -> list[dict]:
    rows = []
    index = 1
    for offset in range(20):
        rows.append(_program(f"\u51b2\u523a\u5927\u5b66{offset}", CS_MAJOR, user_score + 19, 3000 + offset, index))
        index += 1
    for offset in range(40):
        rows.append(_program(f"\u7a33\u59a5\u5927\u5b66{offset}", AI_MAJOR, user_score - 4, 9000 + offset, index))
        index += 1
    for offset in range(20):
        rows.append(_program(f"\u4fdd\u5e95\u5927\u5b66{offset}", SOFTWARE_MAJOR, user_score - 31, 15000 + offset, index))
        index += 1
    return rows


def _uneven_aspire_band_programs(user_score: int = 655) -> list[dict]:
    rows = []
    index = 1
    gap_counts = {15: 20, 14: 4, 13: 4, 12: 4, 11: 4}
    for gap, count in gap_counts.items():
        for offset in range(count):
            rows.append(_program(f"\u5747\u8861\u51b2\u523a\u5927\u5b66{gap}_{offset}", CS_MAJOR, user_score + gap, 4000 + index, index))
            index += 1
    for offset in range(80):
        rows.append(_program(f"\u5747\u8861\u7a33\u59a5\u5927\u5b66{offset}", SOFTWARE_MAJOR, user_score - 1, 9000 + index, index))
        index += 1
    return rows


def _custom_strategy_with_aspire_shortage() -> dict:
    return {
        "mode": "custom",
        "bands": [
            {"id": "aspire_15_20", "tier": "aspire", "minGap": 15, "maxGap": 20, "targetSlots": 5, "candidateSlots": 20},
            {"id": "aspire_10_15", "tier": "aspire", "minGap": 10, "maxGap": 15, "targetSlots": 5, "candidateSlots": 0},
            {"id": "aspire_5_10", "tier": "aspire", "minGap": 5, "maxGap": 10, "targetSlots": 5, "candidateSlots": 0},
            {"id": "aspire_0_5", "tier": "aspire", "minGap": 0, "maxGap": 5, "targetSlots": 5, "candidateSlots": 0},
            {"id": "stable_0_5", "tier": "stable", "minGap": -5, "maxGap": 0, "targetSlots": 40, "candidateSlots": 40},
            {"id": "safe_30_35", "tier": "safe", "minGap": -35, "maxGap": -30, "targetSlots": 20, "candidateSlots": 20},
        ],
    }


class StrategyRecommenderTests(unittest.TestCase):
    def _profile(self, score: int = 655) -> dict:
        return {
            "score": score,
            "rank": 7800,
            "subjects": [PHYSICS, CHEMISTRY, BIOLOGY],
            "provincePreferences": [],
            "majorCategories": [COMPUTER_CATEGORY],
            "majorPreferences": [CS_MAJOR, AI_MAJOR, SOFTWARE_MAJOR],
            "allowPrivate": True,
            "allowCooperation": True,
        }

    def test_default_strategy_returns_160_candidates_and_80_default_wishlist(self):
        result = recommend_choices(_enough_computer_programs(), self._profile())

        self.assertEqual(result["strategy"]["targetUnits"], 80)
        self.assertEqual(result["strategy"]["candidateUnits"], 160)
        self.assertEqual(len(result["candidatePool"]), 160)
        self.assertEqual(len(result["defaultWishlist"]), 80)
        self.assertEqual(len(result["aspire"]), 20)
        self.assertEqual(len(result["stable"]), 40)
        self.assertEqual(len(result["safe"]), 20)

    def test_candidate_pool_omits_heavy_detail_fields_for_tunnel_stability(self):
        result = recommend_choices(_enough_computer_programs(), self._profile())

        self.assertTrue(result["candidatePool"])
        self.assertTrue(result["defaultWishlist"])
        candidate = result["candidatePool"][0]
        wishlist_item = result["defaultWishlist"][0]

        for field in ["sourceEvidence", "officialFields", "reasonDetails", "riskFlags"]:
            self.assertNotIn(field, candidate)
        self.assertIn("sourceEvidence", wishlist_item)
        self.assertIn("officialFields", wishlist_item)

    def test_risk_preference_strategies_have_expected_tier_targets(self):
        expected = {
            "均衡": {"aspire": 20, "stable": 40, "safe": 20},
            "稳妥": {"aspire": 10, "stable": 45, "safe": 25},
            "冲刺": {"aspire": 30, "stable": 40, "safe": 10},
        }

        for preference, tier_targets in expected.items():
            with self.subTest(preference=preference):
                strategy = strategy_for_risk_preference(preference)
                actual = {
                    tier: sum(band["targetSlots"] for band in strategy["bands"] if band["tier"] == tier)
                    for tier in ["aspire", "stable", "safe"]
                }

                self.assertEqual(actual, tier_targets)
                self.assertEqual(sum(actual.values()), 80)
                self.assertEqual(
                    sum(band["candidateSlots"] for band in strategy["bands"]),
                    160,
                )

    def test_default_score_bands_classify_programs_by_score_gap(self):
        result = recommend_choices(_enough_computer_programs(), self._profile())
        pool_by_gap = {item["scoreGap"]: item["scoreBand"] for item in result["candidatePool"]}

        self.assertEqual(pool_by_gap[16], "+15~+20")
        self.assertEqual(pool_by_gap[2], "+0~+5")
        self.assertEqual(pool_by_gap[-2], "-0~-5")
        self.assertEqual(pool_by_gap[-12], "-10~-15")
        self.assertEqual(pool_by_gap[-18], "-15~-20")

    def test_computer_direction_sorts_by_score_before_lower_score_exact_name(self):
        result = recommend_choices(OFFICIAL_REFERENCE_PROGRAMS, self._profile())
        wishlist = result["defaultWishlist"]
        hdu_ai_index = next(
            index
            for index, item in enumerate(wishlist)
            if item["university"] == HDU and item["major"] == AI_MAJOR
        )
        ocean_positions = [
            index
            for index, item in enumerate(wishlist)
            if item["university"] == OCEAN and item["major"] == CS_MAJOR
        ]
        if ocean_positions:
            self.assertLess(hdu_ai_index, ocean_positions[0])

    def test_custom_strategy_changes_band_targets_and_candidate_counts(self):
        strategy = {
            "mode": "custom",
            "bands": [
                {"id": "aspire_15_20", "tier": "aspire", "minGap": 15, "maxGap": 20, "targetSlots": 5, "candidateSlots": 10},
                {"id": "aspire_10_15", "tier": "aspire", "minGap": 10, "maxGap": 15, "targetSlots": 5, "candidateSlots": 10},
                {"id": "aspire_5_10", "tier": "aspire", "minGap": 5, "maxGap": 10, "targetSlots": 5, "candidateSlots": 10},
                {"id": "aspire_0_5", "tier": "aspire", "minGap": 0, "maxGap": 5, "targetSlots": 5, "candidateSlots": 10},
                {"id": "stable_0_5", "tier": "stable", "minGap": -5, "maxGap": 0, "targetSlots": 10, "candidateSlots": 20},
                {"id": "stable_5_10", "tier": "stable", "minGap": -10, "maxGap": -5, "targetSlots": 15, "candidateSlots": 30},
                {"id": "stable_10_15", "tier": "stable", "minGap": -15, "maxGap": -10, "targetSlots": 10, "candidateSlots": 20},
                {"id": "safe_15_20", "tier": "safe", "minGap": -20, "maxGap": -15, "targetSlots": 5, "candidateSlots": 10},
                {"id": "safe_20_25", "tier": "safe", "minGap": -25, "maxGap": -20, "targetSlots": 5, "candidateSlots": 10},
                {"id": "safe_25_30", "tier": "safe", "minGap": -30, "maxGap": -25, "targetSlots": 5, "candidateSlots": 10},
                {"id": "safe_30_35", "tier": "safe", "minGap": -35, "maxGap": -30, "targetSlots": 10, "candidateSlots": 20},
            ],
        }

        result = recommend_choices(_enough_computer_programs(), self._profile(), strategy_config=strategy)

        stable_0_5 = next(band for band in result["strategy"]["bands"] if band["id"] == "stable_0_5")
        safe_30_35 = next(band for band in result["strategy"]["bands"] if band["id"] == "safe_30_35")
        self.assertEqual(stable_0_5["targetSlots"], 10)
        self.assertEqual(stable_0_5["candidateSlots"], 20)
        self.assertEqual(safe_30_35["targetSlots"], 10)
        self.assertEqual(safe_30_35["candidateSlots"], 20)
        self.assertEqual(result["strategy"]["targetUnits"], 80)
        self.assertEqual(result["strategy"]["candidateUnits"], 160)

    def test_same_tier_adjacent_bands_supply_candidate_shortage_without_cross_tier_wishlist_fill(self):
        result = recommend_choices(_same_tier_stable_programs(), self._profile())

        stable_pool = [item for item in result["candidatePool"] if item["tier"] == "stable"]
        all_items = result["aspire"] + result["stable"] + result["safe"]

        self.assertEqual(len(stable_pool), 80)
        self.assertEqual(len(result["stable"]), 40)
        self.assertEqual(result["totalUnits"], 40)
        self.assertEqual(all_items, result["stable"])
        self.assertTrue(any(item["bandId"] == "stable_0_5" for item in stable_pool))
        self.assertTrue(any(shortage["bandId"] == "stable_5_10" for shortage in result["strategy"]["shortages"]))
        self.assertTrue(any(shortage["bandId"] == "stable_10_15" for shortage in result["strategy"]["shortages"]))

    def test_default_wishlist_final_order_is_score_desc_even_when_shortage_fill_adds_aspire_items(self):
        result = recommend_choices(
            _programs_with_missing_aspire_bands(),
            self._profile(score=634),
            strategy_config=_custom_strategy_with_aspire_shortage(),
        )

        scores = [int(item["min_score"]) for item in result["defaultWishlist"]]
        self.assertEqual(len(scores), 80)
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertGreaterEqual(scores[-1], 603)

    def test_default_wishlist_balances_each_score_gap_inside_the_same_band(self):
        strategy = {
            "mode": "custom",
            "bands": [
                {"id": "aspire_10_15", "tier": "aspire", "minGap": 10, "maxGap": 15, "targetSlots": 5, "candidateSlots": 10},
                {"id": "stable_0_5", "tier": "stable", "minGap": -5, "maxGap": 0, "targetSlots": 75, "candidateSlots": 80},
            ],
        }

        result = recommend_choices(
            _uneven_aspire_band_programs(),
            self._profile(),
            strategy_config=strategy,
        )

        pool_gaps = [
            item["scoreGap"]
            for item in result["candidatePool"]
            if item["bandId"] == "aspire_10_15"
        ]
        wishlist_gaps = [
            item["scoreGap"]
            for item in result["defaultWishlist"]
            if item["bandId"] == "aspire_10_15"
        ]

        self.assertEqual(len(pool_gaps), 10)
        self.assertEqual({gap: pool_gaps.count(gap) for gap in [11, 12, 13, 14, 15]}, {11: 2, 12: 2, 13: 2, 14: 2, 15: 2})
        self.assertEqual(len(wishlist_gaps), 5)
        self.assertEqual(set(wishlist_gaps), {11, 12, 13, 14, 15})

    def test_custom_strategy_accepts_generated_band_ids_and_labels_ranges(self):
        strategy = {
            "mode": "custom",
            "bands": [
                {"id": "custom_1", "tier": "aspire", "minGap": 20, "maxGap": 25, "targetSlots": 20, "candidateSlots": 100},
                {"id": "custom_2", "tier": "stable", "minGap": -5, "maxGap": 0, "targetSlots": 40, "candidateSlots": 200},
                {"id": "custom_3", "tier": "safe", "minGap": -35, "maxGap": -20, "targetSlots": 20, "candidateSlots": 100},
            ],
        }

        result = recommend_choices(_enough_computer_programs(), self._profile(), strategy_config=strategy)

        by_id = {band["id"]: band for band in result["strategy"]["bands"]}
        self.assertEqual(by_id["custom_1"]["scoreBand"], "+20~+25")
        self.assertEqual(by_id["custom_1"]["label"], "高20~25分")
        self.assertEqual(result["strategy"]["targetUnits"], 80)
        self.assertEqual(result["strategy"]["candidateUnits"], 400)

    def test_custom_strategy_rejects_overlapping_or_reversed_score_ranges(self):
        overlapping = {
            "mode": "custom",
            "bands": [
                {"id": "custom_1", "tier": "aspire", "minGap": 10, "maxGap": 20, "targetSlots": 40, "candidateSlots": 40},
                {"id": "custom_2", "tier": "stable", "minGap": 15, "maxGap": 25, "targetSlots": 40, "candidateSlots": 40},
            ],
        }
        reversed_range = {
            "mode": "custom",
            "bands": [
                {"id": "custom_1", "tier": "aspire", "minGap": 20, "maxGap": 10, "targetSlots": 80, "candidateSlots": 80},
            ],
        }

        with self.assertRaisesRegex(ValueError, "不能重叠"):
            recommend_choices(_enough_computer_programs(), self._profile(), strategy_config=overlapping)
        with self.assertRaisesRegex(ValueError, "最低分差不能大于最高分差"):
            recommend_choices(_enough_computer_programs(), self._profile(), strategy_config=reversed_range)


if __name__ == "__main__":
    unittest.main()
