#!/bin/bash
# 七猫小说快速发布脚本

CHAPTER=$1

if [ -z "$CHAPTER" ]; then
    echo "使用方法:"
    echo "  ./publish.sh 1        # 发布第1章"
    echo "  ./publish.sh 1-10     # 批量发布1-10章"
    echo ""
    echo "或直接使用:"
    echo "  python hybrid_publisher.py -c 1"
    echo "  python hybrid_publisher.py -r 1-10"
    exit 1
fi

if [[ $CHAPTER == *"-"* ]]; then
    # 范围发布
    python hybrid_publisher.py -r "$CHAPTER"
else
    # 单章发布
    python hybrid_publisher.py -c "$CHAPTER"
fi
