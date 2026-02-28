#!/usr/bin/env python3
"""
基金行情机器人运行脚本
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from fund_bot import main

if __name__ == "__main__":
    print("开始运行基金行情机器人...")
    main()
