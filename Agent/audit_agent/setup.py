"""
审核Agent包配置文件
"""

from setuptools import setup, find_packages

setup(
    name="audit-agent",
    version="1.0.0",
    description="基于知识库和智能推理的自动化审核Agent系统",
    author="Audit Team",
    packages=find_packages(),
    install_requires=[
        # 添加必要的依赖
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "audit-demo=audit_agent.run_demo:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)
