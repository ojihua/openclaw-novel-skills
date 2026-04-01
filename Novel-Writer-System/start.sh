#!/bin/bash
# 小说写作系统启动脚本

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║              小说写作系统 - Novel Writer System               ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 切换到工作目录
cd "$(dirname "$0")"

# 显示菜单
show_menu() {
    echo "请选择操作："
    echo ""
    echo "  1) 运行演示（创建3部小说）"
    echo "  2) 查看热门题材TOP50"
    echo "  3) 查看新兴题材TOP10"
    echo "  4) 获取题材写作指南"
    echo "  5) 评估小说文件"
    echo "  6) 生成市场报告"
    echo "  7) 查看系统状态"
    echo "  0) 退出"
    echo ""
}

# 运行演示
run_demo() {
    echo "正在运行演示..."
    python novel_writer_system.py --demo
}

# 查看热门题材
list_hot_genres() {
    echo "热门题材TOP50："
    python novel_writer_system.py --list-genres
}

# 查看新兴题材
list_emerging_genres() {
    echo "新兴题材TOP10："
    python novel_writer_system.py --list-emerging
}

# 获取写作指南
get_guide() {
    echo "可用题材示例："
    echo "  - 诡异复苏"
    echo "  - 霸道总裁"
    echo "  - 系统流"
    echo "  - 重生逆袭"
    echo "  - 马甲文"
    echo ""
    read -p "请输入题材名称: " genre
    python novel_writer_system.py --guide "$genre"
}

# 评估小说
evaluate_novel() {
    read -p "请输入小说文件路径: " filepath
    if [ -f "$filepath" ]; then
        python novel_writer_system.py --evaluate "$filepath"
    else
        echo "文件不存在: $filepath"
    fi
}

# 生成市场报告
generate_report() {
    echo "正在生成市场报告..."
    python novel_writer_system.py --report
}

# 主循环
while true; do
    show_menu
    read -p "请输入选项 [0-7]: " choice
    
    case $choice in
        1)
            run_demo
            ;;
        2)
            list_hot_genres
            ;;
        3)
            list_emerging_genres
            ;;
        4)
            get_guide
            ;;
        5)
            evaluate_novel
            ;;
        6)
            generate_report
            ;;
        7)
            echo "系统状态："
            python -c "from novel_writer_system import NovelWriterSystem; import json; s = NovelWriterSystem(); print(json.dumps(s.get_system_status(), ensure_ascii=False, indent=2))"
            ;;
        0)
            echo "再见！"
            exit 0
            ;;
        *)
            echo "无效选项，请重新选择"
            ;;
    esac
    
    echo ""
    read -p "按回车键继续..."
    clear
done
