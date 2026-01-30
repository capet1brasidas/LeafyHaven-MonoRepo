import os
from _pyrepl import console

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 加载 .env 文件
load_dotenv()

def _db_engine_from_env():
    """从 .env 构建 SQLAlchemy engine，若无则返回 None。"""
    url = os.getenv("DATABASE_URL")
    print(f"url: {url}")
    if not url:
        host = os.getenv("PGHOST")
        db = os.getenv("PGDATABASE")
        user = os.getenv("PGUSER")
        pwd = os.getenv("PGPASSWORD")
        port = os.getenv("PGPORT", "5432")
        if all([host, db, user, pwd]):
            url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}"
    return create_engine(url) if url else None


def test_select_plants():
    """测试从数据库读取 plants 表"""
    engine = _db_engine_from_env()
    if engine is None:
        print("❌ 无法创建数据库连接，请检查 .env 配置。")
        return

    try:
        with engine.begin() as conn:
            df = pd.read_sql(text("SELECT * FROM intensive_rooftop where building_id=7371;"), conn)
            print("✅ 数据库连接成功，前10行数据如下：")
            print(df.head())
            print(df)
    except Exception as e:
        print(f"❌ 查询失败: {e}")


if __name__ == "__main__":
    test_select_plants()