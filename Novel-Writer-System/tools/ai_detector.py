#!/usr/bin/env python3
"""
AI痕迹检测工具
检测并消除小说中的AI痕迹词汇
"""

import re
import json
from pathlib import Path
from typing import List, Tuple, Dict
from dataclasses import dataclass


@dataclass
class AIWordMatch:
    """AI词汇匹配结果"""
    word: str
    position: int
    context: str
    suggestion: str


class AIDetector:
    """AI痕迹检测器"""
    
    def __init__(self):
        # AI痕迹词汇黑名单
        self.ai_words = {
            # 高优先级（必须替换）
            "high_priority": [
                "值得注意的是",
                "需要指出的是",
                "不得不说",
                "众所周知",
                "从某种意义上说",
                "不可否认的是",
                "总而言之",
                "综上所述",
                "由此可见",
                "显然，",
                "显然的",
                "值得一提的是",
                "必须承认",
                "平心而论",
                "客观地说",
                "坦率地说",
                "实事求是地说",
                "换句话说",
                "简而言之",
                "归根结底",
            ],
            # 中优先级（建议替换）
            "medium_priority": [
                "显然",
                "明显",
                "事实上",
                "实际上",
                "其实",
                "本质上",
                "根本上",
                "简单来说",
                "严格来说",
                "一般来说",
                "通常情况下",
                "在某种意义上",
                "从某种角度",
                "不难发现",
                "不难看出",
                "毫无疑问",
                "毋庸置疑",
                "显而易见",
            ],
            # 低优先级（根据上下文决定）
            "low_priority": [
                "此外",
                "另外",
                "同时",
                "另一方面",
                "不仅如此",
                "更重要的是",
                "尤其",
                "特别",
                "关键",
                "核心",
                "重点",
            ]
        }
        
        # 替换建议
        self.replacements = {
            "值得注意的是": "",
            "需要指出的是": "",
            "不得不说": "说实话",
            "众所周知": "大家都晓得",
            "从某种意义上说": "说到底",
            "不可否认的是": "确实",
            "总而言之": "总之",
            "综上所述": "说到底",
            "由此可见": "可见",
            "显然，": "",
            "显然的": "",
            "值得一提的是": "",
            "必须承认": "承认",
            "平心而论": "说实话",
            "客观地说": "",
            "坦率地说": "说实话",
            "实事求是地说": "",
            "换句话说": "",
            "简而言之": "",
            "归根结底": "说到底",
            "显然": "明显",
            "事实上": "",
            "实际上": "",
            "其实": "",
            "不难发现": "",
            "不难看出": "",
            "毫无疑问": "",
            "毋庸置疑": "",
            "显而易见": "",
        }
    
    def detect(self, content: str) -> List[AIWordMatch]:
        """检测AI痕迹词汇"""
        matches = []
        
        for priority, words in self.ai_words.items():
            for word in words:
                for match in re.finditer(re.escape(word), content):
                    start = max(0, match.start() - 20)
                    end = min(len(content), match.end() + 20)
                    context = content[start:end]
                    suggestion = self.replacements.get(word, "[建议删除或改写]")
                    
                    matches.append(AIWordMatch(
                        word=word,
                        position=match.start(),
                        context=context,
                        suggestion=suggestion
                    ))
        
        matches.sort(key=lambda x: x.position)
        return matches
    
    def calculate_ai_degree(self, content: str) -> float:
        """计算AI痕迹程度"""
        matches = self.detect(content)
        
        if not content:
            return 0.0
        
        weighted_count = 0
        for m in matches:
            if m.word in self.ai_words["high_priority"]:
                weighted_count += 3
            elif m.word in self.ai_words["medium_priority"]:
                weighted_count += 2
            else:
                weighted_count += 1
        
        total_chars = len(content)
        density = (weighted_count / (total_chars / 1000)) if total_chars > 0 else 0
        ai_degree = min(density * 10, 100)
        
        return round(ai_degree, 2)
    
    def suggest_improvements(self, content: str) -> List[str]:
        """生成改进建议"""
        matches = self.detect(content)
        suggestions = []
        
        if not matches:
            suggestions.append("✓ 未检测到明显的AI痕迹词汇")
            return suggestions
        
        high_count = sum(1 for m in matches if m.word in self.ai_words["high_priority"])
        medium_count = sum(1 for m in matches if m.word in self.ai_words["medium_priority"])
        low_count = sum(1 for m in matches if m.word in self.ai_words["low_priority"])
        
        suggestions.append(f"检测到 {len(matches)} 个AI痕迹词汇:")
        suggestions.append(f"  - 高优先级: {high_count} 个（必须替换）")
        suggestions.append(f"  - 中优先级: {medium_count} 个（建议替换）")
        suggestions.append(f"  - 低优先级: {low_count} 个（根据上下文决定）")
        
        return suggestions
    
    def auto_fix(self, content: str) -> str:
        """自动修复AI痕迹"""
        fixed_content = content
        
        for word in self.ai_words["high_priority"]:
            if word in self.replacements:
                replacement = self.replacements[word]
                if replacement:
                    fixed_content = fixed_content.replace(word, replacement)
                else:
                    fixed_content = fixed_content.replace(word + "，", "")
                    fixed_content = fixed_content.replace(word + "。", "。")
                    fixed_content = fixed_content.replace(word, "")
        
        fixed_content = re.sub(r'\s+', ' ', fixed_content)
        fixed_content = re.sub(r'，+', '，', fixed_content)
        fixed_content = re.sub(r'。+', '。', fixed_content)
        fixed_content = re.sub(r'，。', '。', fixed_content)
        
        return fixed_content.strip()


def main():
    """测试AI检测器"""
    detector = AIDetector()
    
    # 测试文本
    test_text = """
    值得注意的是，陆天机的实力不容小觑。
    众所周知，天机阁的传人都有特殊的能力。
    不得不说，这场战斗非常激烈。
    从某种意义上说，这是他成长的机会。
    综上所述，陆天机最终获得了胜利。
    """
    
    print("=" * 50)
    print("AI痕迹检测测试")
    print("=" * 50)
    
    ai_degree = detector.calculate_ai_degree(test_text)
    print(f"\nAI痕迹: {ai_degree}%")
    
    suggestions = detector.suggest_improvements(test_text)
    print("\n改进建议:")
    for s in suggestions:
        print(s)
    
    fixed = detector.auto_fix(test_text)
    print("\n修复后:")
    print(fixed)
    
    new_ai_degree = detector.calculate_ai_degree(fixed)
    print(f"\n修复后AI痕迹: {new_ai_degree}%")


if __name__ == '__main__':
    main()
