from __future__ import annotations

from backend.data_store import DataStore
from backend.official_admissions import import_zhejiang_exam_excels


def main() -> None:
    store = DataStore()
    store.initialize()
    store.seed_official_reference_data()
    imported = import_zhejiang_exam_excels(store)
    if imported:
        total = sum(item["parsedCount"] for item in imported)
        print(f"已解析浙江考试院官方投档表：{total} 条")
    print(f"数据库已初始化，当前官方参考专业数：{store.official_program_count()}")


if __name__ == "__main__":
    main()
