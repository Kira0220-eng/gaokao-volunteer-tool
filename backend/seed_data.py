from __future__ import annotations

from backend.data_store import DataStore


def main() -> None:
    store = DataStore()
    store.initialize()
    store.seed_demo_data()
    print(f"数据库已初始化，当前示例专业数：{store.program_count()}")


if __name__ == "__main__":
    main()
