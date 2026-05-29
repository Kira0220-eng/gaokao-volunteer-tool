from __future__ import annotations

from backend.data_store import DataStore


def main() -> None:
    store = DataStore()
    store.initialize()
    store.seed_official_reference_data()
    print(f"数据库已初始化，当前官方参考专业数：{store.official_program_count()}")


if __name__ == "__main__":
    main()
