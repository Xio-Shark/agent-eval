"""Pytest: 在导入应用前设置内存库，保证测试与本地 todos.db 隔离。"""
import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
