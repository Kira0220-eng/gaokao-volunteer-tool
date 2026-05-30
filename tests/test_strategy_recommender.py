import unittest

from backend.data_store import OFFICIAL_REFERENCE_PROGRAMS
from backend.recommender import recommend_choices


PHYSICS = "\u7269\u7406"
CHEMISTRY = "\u5316\u5b66"
BIOLOGY = "\u751f\u7269"
ZHEJIANG = "\u6d59\u6c5f"
COMPUTER_CATEGORY = "\u8ba1\u7b97\u673a\u7c7b"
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


class StrategyRecommenderTests(unittest.TestCase):
    def _profile(self, score: int = 655) -> dict:
        return {
            "score": score,
            "rank": 7800,
            "subjects": [PHYSICS, CHEMISTRY, BIOLOGY],
            "provincePreferences": [],
            "majorCategories": [COMPUTER_CATEGORY],
            "majorPreferences": [],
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


if __name__ == "__main__":
    unittest.main()
