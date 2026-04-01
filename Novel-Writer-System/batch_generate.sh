#!/bin/bash
# 《天机秘录》批量章节生成脚本
# 每10章汇报一次

echo "=================================="
echo "《天机秘录》批量章节生成"
echo "=================================="
echo ""

# 配置
START_CHAPTER=5
END_CHAPTER=300
BATCH_SIZE=10

# 统计
TOTAL=$((END_CHAPTER - START_CHAPTER + 1))
COMPLETED=0

echo "生成范围: 第${START_CHAPTER}章 - 第${END_CHAPTER}章"
echo "目标数量: ${TOTAL}章"
echo "批次大小: 每${BATCH_SIZE}章汇报一次"
echo ""

# 循环生成
for ((batch_start=START_CHAPTER; batch_start<=END_CHAPTER; batch_start+=BATCH_SIZE)); do
    batch_end=$((batch_start + BATCH_SIZE - 1))
    if [ $batch_end -gt $END_CHAPTER ]; then
        batch_end=$END_CHAPTER
    fi
    
    echo "=================================="
    echo "正在生成: 第${batch_start}-${batch_end}章"
    echo "=================================="
    
    # 生成这一批的章节
    for ((ch=batch_start; ch<=batch_end; ch++)); do
        chapter_file="output/generated_chapters/chapter_$(printf "%03d" $ch).txt"
        
        if [ -f "$chapter_file" ]; then
            echo "  [跳过] 第$(printf "%03d" $ch)章已存在"
            continue
        fi
        
        echo "  [生成] 第$(printf "%03d" $ch)章..."
        
        # 调用Python生成单章
        python3 agents/single_chapter_generator.py $ch
        
        if [ $? -eq 0 ]; then
            COMPLETED=$((COMPLETED + 1))
            echo "  [完成] 第$(printf "%03d" $ch)章"
        else
            echo "  [失败] 第$(printf "%03d" $ch)章"
        fi
    done
    
    # 汇报进度
    echo ""
    echo "=================================="
    echo "📊 进度报告: 第${batch_start}-${batch_end}章"
    echo "=================================="
    
    # 统计本批次
    batch_count=0
    batch_words=0
    for ((ch=batch_start; ch<=batch_end; ch++)); do
        chapter_file="output/generated_chapters/chapter_$(printf "%03d" $ch).txt"
        if [ -f "$chapter_file" ]; then
            batch_count=$((batch_count + 1))
            # 统计字数（中文字符）
            words=$(python3 -c "
import sys
with open('$chapter_file', 'r', encoding='utf-8') as f:
    content = f.read()
    chinese = sum(1 for c in content if '\u4e00' <= c <= '\u9fff')
    print(chinese)
")
            batch_words=$((batch_words + words))
            echo "  ✅ 第$(printf "%03d" $ch)章: ${words}字"
        fi
    done
    
    echo "----------------------------------"
    echo "  📈 本批次: ${batch_count}章"
    echo "  📝 本批次字数: ${batch_words}字"
    echo "  📊 总计完成: ${COMPLETED}/${TOTAL}章"
    echo "  📊 完成进度: $((COMPLETED * 100 / TOTAL))%"
    echo "=================================="
    echo ""
    
    # 询问是否继续
    if [ $batch_end -lt $END_CHAPTER ]; then
        echo "已完成第${batch_start}-${batch_end}章"
        echo "准备继续生成第$((batch_end + 1))-$((batch_end + BATCH_SIZE))章..."
        echo ""
        sleep 2
    fi
done

echo ""
echo "=================================="
echo "🎉 批量生成完成！"
echo "=================================="
echo "  ✅ 总完成: ${COMPLETED}章"
echo "  📁 保存位置: output/generated_chapters/"
echo "=================================="
