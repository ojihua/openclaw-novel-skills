#!/usr/bin/env python3
"""
综合性小说评分系统
多维度评估小说质量，提供改进建议
"""

import re
import json
import math
from typing import Dict, List, Tuple
from dataclasses import dataclass
from pathlib import Path


@dataclass
class EvaluationResult:
    """评分结果"""
    total_score: float
    dimension_scores: Dict[str, float]
    ai_degree: float
    writing_level: str
    logic_score: float
    foreshadowing_score: float
    readability_score: float
    market_potential: float
    suggestions: List[str]
    summary: str


class NovelEvaluator:
    """小说综合评分器"""
    
    def __init__(self):
        # AI痕迹检测关键词
        self.ai_patterns = [
            r'值得注意的是',
            r'需要指出的是',
            r'不得不说',
            r'众所周知',
            r'从某种意义上说',
            r'不可否认的是',
            r'总而言之',
            r'综上所述',
            r'由此可见',
            r'显然',
            r'显然，',
            r'显然的',
            r'可以想见',
            r'可想而知',
            r'毫无疑问',
            r'毋庸置疑',
            r'必须承认',
            r'应当指出',
            r'值得一提的是',
            r'特别需要强调的是',
        ]
        
        # 重复用词模式
        self.repetitive_patterns = [
            r'(.)\1{3,}',  # 重复字符
        ]
        
        # 逻辑连接词
        self.logic_markers = [
            '因为', '所以', '因此', '于是', '但是', '然而', '不过',
            '虽然', '尽管', '即使', '如果', '那么', '否则', '而且',
            '并且', '同时', '此外', '另外', '首先', '其次', '最后'
        ]
        
        # 伏笔相关词汇
        self.foreshadowing_markers = [
            '原来', '竟然', '没想到', '原来如此', '难怪', '怪不得',
            '之前', '早已', '早就', '伏笔', '暗示', '预示', '征兆',
            '端倪', '迹象', '预示', '预兆'
        ]
    
    def evaluate(self, content: str, title: str = "", genre: str = "") -> EvaluationResult:
        """
        综合评估小说
        
        Args:
            content: 小说内容
            title: 小说标题
            genre: 小说类型
        
        Returns:
            EvaluationResult: 评分结果
        """
        # 1. AI痕迹检测
        ai_degree = self._detect_ai_degree(content)
        
        # 2. 写作功底评估
        writing_score = self._evaluate_writing(content)
        
        # 3. 逻辑连贯性
        logic_score = self._evaluate_logic(content)
        
        # 4. 伏笔回收评估
        foreshadowing_score = self._evaluate_foreshadowing(content)
        
        # 5. 可读性评估
        readability_score = self._evaluate_readability(content)
        
        # 6. 市场潜力评估
        market_score = self._evaluate_market_potential(content, title, genre)
        
        # 7. 人物塑造
        character_score = self._evaluate_characters(content)
        
        # 8. 情节张力
        plot_score = self._evaluate_plot(content)
        
        # 9. 节奏把控
        pacing_score = self._evaluate_pacing(content)
        
        # 10. 文笔风格
        style_score = self._evaluate_style(content)
        
        # 计算总分
        dimension_scores = {
            'ai_degree': round(ai_degree, 2),
            'writing': round(writing_score, 2),
            'logic': round(logic_score, 2),
            'foreshadowing': round(foreshadowing_score, 2),
            'readability': round(readability_score, 2),
            'market_potential': round(market_score, 2),
            'character': round(character_score, 2),
            'plot': round(plot_score, 2),
            'pacing': round(pacing_score, 2),
            'style': round(style_score, 2),
        }
        
        # 综合得分（AI度越低越好，其他越高越好）
        total_score = (
            (100 - ai_degree) * 0.15 +  # AI度反向计算
            writing_score * 0.15 +
            logic_score * 0.10 +
            foreshadowing_score * 0.10 +
            readability_score * 0.10 +
            market_score * 0.15 +
            character_score * 0.10 +
            plot_score * 0.10 +
            pacing_score * 0.05
        )
        
        # 写作水平评级
        writing_level = self._get_writing_level(total_score)
        
        # 生成建议
        suggestions = self._generate_suggestions(
            content, dimension_scores, ai_degree
        )
        
        # 生成总结
        summary = self._generate_summary(dimension_scores, total_score)
        
        return EvaluationResult(
            total_score=round(total_score, 2),
            dimension_scores=dimension_scores,
            ai_degree=round(ai_degree, 2),
            writing_level=writing_level,
            logic_score=round(logic_score, 2),
            foreshadowing_score=round(foreshadowing_score, 2),
            readability_score=round(readability_score, 2),
            market_potential=round(market_score, 2),
            suggestions=suggestions,
            summary=summary
        )
    
    def _detect_ai_degree(self, content: str) -> float:
        """检测AI写作痕迹程度"""
        ai_markers_found = 0
        total_patterns = len(self.ai_patterns)
        
        for pattern in self.ai_patterns:
            matches = re.findall(pattern, content)
            ai_markers_found += len(matches)
        
        # 计算AI度（基于AI模式出现频率）
        content_length = len(content)
        if content_length == 0:
            return 100.0
        
        # 每1000字中AI模式出现次数
        ai_density = (ai_markers_found / content_length) * 1000
        
        # 句式重复度
        sentences = re.split(r'[。！？]', content)
        sentence_patterns = {}
        for sent in sentences:
            sent = sent.strip()
            if len(sent) > 10:
                # 提取句式结构
                pattern = re.sub(r'[\u4e00-\u9fa5]', '字', sent)
                sentence_patterns[pattern] = sentence_patterns.get(pattern, 0) + 1
        
        # 重复句式比例
        repetitive_ratio = sum(1 for count in sentence_patterns.values() if count > 2) / max(len(sentence_patterns), 1)
        
        # 词汇多样性
        words = re.findall(r'[\u4e00-\u9fa5]', content)
        unique_words = len(set(words))
        total_words = len(words)
        vocabulary_richness = unique_words / max(total_words, 1)
        
        # 综合AI度计算
        ai_degree = (
            min(ai_density * 10, 40) +  # AI模式密度
            repetitive_ratio * 30 +      # 句式重复度
            (1 - vocabulary_richness) * 30  # 词汇贫乏度
        )
        
        return min(ai_degree, 100)
    
    def _evaluate_writing(self, content: str) -> float:
        """评估写作功底"""
        score = 100.0
        
        # 检查标点使用
        punctuation_ratio = len(re.findall(r'[，。！？；：""''（）]', content)) / max(len(content), 1)
        if punctuation_ratio < 0.05:
            score -= 15  # 标点使用过少
        elif punctuation_ratio > 0.2:
            score -= 10  # 标点使用过多
        
        # 检查段落长度
        paragraphs = content.split('\n\n')
        avg_para_length = sum(len(p) for p in paragraphs) / max(len(paragraphs), 1)
        if avg_para_length > 500:
            score -= 10  # 段落过长
        elif avg_para_length < 50:
            score -= 5   # 段落过短
        
        # 检查对话比例
        dialogues = re.findall(r'[""'']([^""'']+)[""'']', content)
        dialogue_ratio = sum(len(d) for d in dialogues) / max(len(content), 1)
        if dialogue_ratio < 0.1:
            score -= 10  # 对话过少
        elif dialogue_ratio > 0.5:
            score -= 5   # 对话过多
        
        # 检查修辞手法
        rhetorical_devices = len(re.findall(r'像|如同|仿佛|犹如|似', content))
        if rhetorical_devices < 3:
            score -= 5   # 修辞过少
        
        return max(score, 0)
    
    def _evaluate_logic(self, content: str) -> float:
        """评估逻辑连贯性"""
        score = 100.0
        
        # 逻辑连接词密度
        logic_count = sum(content.count(marker) for marker in self.logic_markers)
        logic_density = logic_count / max(len(content) / 1000, 1)
        
        if logic_density < 5:
            score -= 20  # 逻辑连接过少
        elif logic_density > 30:
            score -= 10  # 逻辑连接过多
        
        # 检查时间线索
        time_markers = ['早上', '中午', '晚上', '第二天', '几天后', '一个月后', '一年后']
        time_transitions = sum(content.count(marker) for marker in time_markers)
        if time_transitions < 2 and len(content) > 5000:
            score -= 10  # 时间线索不清晰
        
        # 检查因果关系
        cause_effect = len(re.findall(r'因为.*所以|由于.*因此|既然.*就', content))
        if cause_effect < 3 and len(content) > 3000:
            score -= 10  # 因果关系不明确
        
        return max(score, 0)
    
    def _evaluate_foreshadowing(self, content: str) -> float:
        """评估伏笔回收"""
        score = 100.0
        
        # 伏笔标记数量
        foreshadowing_count = sum(content.count(marker) for marker in self.foreshadowing_markers)
        
        # 早期伏笔设置
        early_foreshadowing = len(re.findall(r'不知|奇怪|异样|隐约|似乎|好像', content[:len(content)//3]))
        
        # 后期伏笔回收
        late_resolution = len(re.findall(r'原来|竟然|没想到|难怪|怪不得', content[len(content)*2//3:]))
        
        # 计算回收率
        if early_foreshadowing > 0:
            recovery_rate = min(late_resolution / early_foreshadowing, 1.0)
        else:
            recovery_rate = 0.5
        
        score = score * recovery_rate + foreshadowing_count * 2
        
        return min(score, 100)
    
    def _evaluate_readability(self, content: str) -> float:
        """评估可读性"""
        score = 100.0
        
        # 句子长度
        sentences = re.split(r'[。！？]', content)
        avg_sentence_length = sum(len(s) for s in sentences) / max(len(sentences), 1)
        
        if avg_sentence_length > 80:
            score -= 20  # 句子过长
        elif avg_sentence_length < 10:
            score -= 10  # 句子过短
        
        # 生僻字检查
        rare_chars = len(re.findall(r'[饕餮魑魅魍魉耄耋觊觎]', content))
        if rare_chars > 10:
            score -= 10  # 生僻字过多
        
        # 段落结构
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        if len(paragraphs) < 5 and len(content) > 2000:
            score -= 15  # 段落过少
        
        # 开头吸引力
        opening = content[:500]
        hook_indicators = ['突然', '竟然', '没想到', '不可思议', '震惊', '惊呆']
        has_hook = any(indicator in opening for indicator in hook_indicators)
        if not has_hook:
            score -= 10  # 开头缺乏吸引力
        
        return max(score, 0)
    
    def _evaluate_market_potential(self, content: str, title: str, genre: str) -> float:
        """评估市场潜力"""
        score = 100.0
        
        # 标题吸引力
        if title:
            title_keywords = ['重生', '穿越', '系统', '修仙', '霸道', '宠妻', '甜宠', 
                           '逆袭', '打脸', '马甲', '团宠', '豪门', '神医', '特工']
            title_score = sum(1 for kw in title_keywords if kw in title) * 5
            score += min(title_score, 20)
        
        # 类型热门度
        hot_genres = ['都市言情', '玄幻修仙', '重生逆袭', '系统流', '甜宠', '悬疑']
        if genre in hot_genres:
            score += 10
        
        # 爽点密度
        satisfaction_markers = ['震惊', '惊呆', '不可思议', '竟然', '原来', '恍然大悟',
                               '打脸', '碾压', '吊打', '秒杀', '反转', '逆袭']
        satisfaction_count = sum(content.count(marker) for marker in satisfaction_markers)
        satisfaction_density = satisfaction_count / max(len(content) / 10000, 1)
        
        if satisfaction_density < 3:
            score -= 15  # 爽点不足
        elif satisfaction_density > 15:
            score += 10  # 爽点密集
        
        # 冲突设置
        conflicts = len(re.findall(r'冲突|矛盾|对立|争执|争吵|斗争|对抗', content))
        if conflicts < 3:
            score -= 10  # 冲突不足
        
        # 悬念设置
        suspense_markers = ['究竟', '到底', '为什么', '怎么回事', '秘密', '真相']
        suspense_count = sum(content.count(marker) for marker in suspense_markers)
        if suspense_count < 5:
            score -= 10  # 悬念不足
        
        return min(max(score, 0), 100)
    
    def _evaluate_characters(self, content: str) -> float:
        """评估人物塑造"""
        score = 100.0
        
        # 人物描写
        character_descriptions = len(re.findall(r'容貌|相貌|眼神|表情|神态|气质|身材', content))
        if character_descriptions < 5:
            score -= 15  # 外貌描写不足
        
        # 心理描写
        psychological = len(re.findall(r'心想|心想道|暗自|心中|内心|思绪', content))
        if psychological < 10:
            score -= 15  # 心理描写不足
        
        # 动作描写
        actions = len(re.findall(r'走|跑|跳|站|坐|看|望|转身|点头|摇头', content))
        if actions < 20:
            score -= 10  # 动作描写不足
        
        # 对话个性化
        dialogues = re.findall(r'[""'']([^""'']+)[""'']', content)
        unique_styles = len(set(len(d) for d in dialogues))
        if unique_styles < 3 and len(dialogues) > 10:
            score -= 10  # 对话风格单一
        
        return max(score, 0)
    
    def _evaluate_plot(self, content: str) -> float:
        """评估情节张力"""
        score = 100.0
        
        # 情节转折点
        turning_points = len(re.findall(r'突然|忽然|瞬间|刹那间|没想到|竟然', content))
        if turning_points < 5:
            score -= 15  # 转折不足
        elif turning_points > 30:
            score += 10  # 转折丰富
        
        # 高潮设置
        climax_markers = ['终于', '最终', '最后', '决战', '对决', '巅峰', '极限']
        climax_count = sum(content.count(marker) for marker in climax_markers)
        if climax_count < 3:
            score -= 10  # 高潮不足
        
        # 节奏变化
        pacing_changes = len(re.findall(r'慢|快|缓|急|紧张|放松|平静', content))
        if pacing_changes < 5:
            score -= 10  # 节奏单一
        
        return max(score, 0)
    
    def _evaluate_pacing(self, content: str) -> float:
        """评估节奏把控"""
        score = 100.0
        
        # 详略得当
        detailed_sections = len(re.findall(r'详细|仔细|慢慢|缓缓', content))
        brief_sections = len(re.findall(r'很快|迅速|立即|马上|转眼间', content))
        
        if detailed_sections < 5:
            score -= 10  # 详写不足
        if brief_sections < 5:
            score -= 10  # 略写不足
        
        # 快慢交替
        if abs(detailed_sections - brief_sections) > 20:
            score -= 15  # 节奏失衡
        
        # 紧凑度
        filler_words = len(re.findall(r'然后|接着|随后|之后', content))
        filler_ratio = filler_words / max(len(content) / 1000, 1)
        if filler_ratio > 10:
            score -= 15  # 过渡词过多，节奏拖沓
        
        return max(score, 0)
    
    def _evaluate_style(self, content: str) -> float:
        """评估文笔风格"""
        score = 100.0
        
        # 词汇丰富度
        words = re.findall(r'[\u4e00-\u9fa5]{2,4}', content)
        unique_words = len(set(words))
        total_words = len(words)
        richness = unique_words / max(total_words, 1)
        
        if richness < 0.3:
            score -= 20  # 词汇贫乏
        elif richness > 0.6:
            score += 10  # 词汇丰富
        
        # 描写细腻度
        descriptive_words = len(re.findall(r'微微|轻轻|缓缓|慢慢|细细|深深|远远', content))
        if descriptive_words < 10:
            score -= 10  # 描写不够细腻
        
        # 情感表达
        emotional_words = len(re.findall(r'感动|激动|愤怒|悲伤|喜悦|兴奋|紧张|害怕', content))
        if emotional_words < 10:
            score -= 10  # 情感表达不足
        
        return max(score, 0)
    
    def _get_writing_level(self, score: float) -> str:
        """根据分数获取写作水平评级"""
        if score >= 90:
            return "大神级"
        elif score >= 80:
            return "优秀"
        elif score >= 70:
            return "良好"
        elif score >= 60:
            return "及格"
        elif score >= 50:
            return "待提升"
        else:
            return "需大幅改进"
    
    def _generate_suggestions(self, content: str, scores: Dict[str, float], ai_degree: float) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        # AI痕迹建议
        if ai_degree > 50:
            suggestions.append("【AI痕迹】AI写作痕迹较重，建议：")
            suggestions.append("  - 减少'值得注意的是'、'不得不说'等AI常用句式")
            suggestions.append("  - 增加更多个性化表达和独特观点")
            suggestions.append("  - 使用更多口语化和生动的描述")
        
        # 写作建议
        if scores['writing'] < 70:
            suggestions.append("【写作功底】建议加强基础写作：")
            suggestions.append("  - 注意段落划分，避免过长段落")
            suggestions.append("  - 增加对话比例，让故事更生动")
            suggestions.append("  - 适当使用修辞手法增强表现力")
        
        # 逻辑建议
        if scores['logic'] < 70:
            suggestions.append("【逻辑连贯】建议优化叙事逻辑：")
            suggestions.append("  - 增加逻辑连接词，使因果更清晰")
            suggestions.append("  - 注意时间线索的交代")
            suggestions.append("  - 确保事件发展有合理的因果关系")
        
        # 伏笔建议
        if scores['foreshadowing'] < 60:
            suggestions.append("【伏笔设置】建议加强伏笔：")
            suggestions.append("  - 前期多设置一些悬念和疑问")
            suggestions.append("  - 后期注意回收前期埋下的伏笔")
            suggestions.append("  - 使用'原来'、'竟然'等词强化反转效果")
        
        # 可读性建议
        if scores['readability'] < 70:
            suggestions.append("【可读性】建议提升阅读体验：")
            suggestions.append("  - 控制句子长度，避免过长句子")
            suggestions.append("  - 开头要有吸引力，快速抓住读者")
            suggestions.append("  - 减少生僻字使用")
        
        # 市场建议
        if scores['market_potential'] < 70:
            suggestions.append("【市场潜力】建议增强市场竞争力：")
            suggestions.append("  - 增加爽点密度，每章至少3-5个")
            suggestions.append("  - 设置更多悬念和冲突")
            suggestions.append("  - 考虑加入当前热门元素")
        
        # 人物建议
        if scores['character'] < 70:
            suggestions.append("【人物塑造】建议丰富人物形象：")
            suggestions.append("  - 增加外貌描写，让人物形象更鲜明")
            suggestions.append("  - 加强心理描写，展现人物内心")
            suggestions.append("  - 让人物对话更具个性化")
        
        # 情节建议
        if scores['plot'] < 70:
            suggestions.append("【情节张力】建议增强故事性：")
            suggestions.append("  - 增加情节转折，避免平铺直叙")
            suggestions.append("  - 设置明确的高潮点")
            suggestions.append("  - 注意节奏的起伏变化")
        
        if not suggestions:
            suggestions.append("【总体评价】小说质量良好，继续保持！")
            suggestions.append("  - 可以尝试在现有基础上增加创新元素")
            suggestions.append("  - 注意保持更新频率")
        
        return suggestions
    
    def _generate_summary(self, scores: Dict[str, float], total_score: float) -> str:
        """生成总结"""
        level = self._get_writing_level(total_score)
        
        strengths = []
        weaknesses = []
        
        for dimension, score in scores.items():
            if dimension == 'ai_degree':
                continue
            if score >= 80:
                strengths.append(dimension)
            elif score < 60:
                weaknesses.append(dimension)
        
        summary = f"综合评分：{total_score}分，评级：{level}\n"
        
        if strengths:
            summary += f"优势项：{', '.join(strengths)}\n"
        if weaknesses:
            summary += f"待改进：{', '.join(weaknesses)}\n"
        
        if total_score >= 80:
            summary += "评价：作品质量优秀，具备较强的市场竞争力，建议保持创作水准并积极投稿。"
        elif total_score >= 70:
            summary += "评价：作品质量良好，经过适当修改完善后具备市场潜力，建议针对性改进后发布。"
        elif total_score >= 60:
            summary += "评价：作品基本合格，但存在明显不足，建议根据改进建议进行大幅修改。"
        else:
            summary += "评价：作品需要大幅改进，建议系统学习写作技巧，参考优秀作品进行提升。"
        
        return summary
    
    def evaluate_file(self, file_path: str) -> EvaluationResult:
        """评估文件"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 从文件名提取标题和类型
        title = path.stem
        genre = ""
        
        return self.evaluate(content, title, genre)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='小说综合评分系统')
    parser.add_argument('file', help='要评分的小说文件路径')
    parser.add_argument('--output', '-o', help='输出结果到文件')
    parser.add_argument('--json', '-j', action='store_true', help='以JSON格式输出')
    
    args = parser.parse_args()
    
    evaluator = NovelEvaluator()
    
    try:
        result = evaluator.evaluate_file(args.file)
        
        if args.json:
            output = {
                'total_score': result.total_score,
                'writing_level': result.writing_level,
                'ai_degree': result.ai_degree,
                'dimension_scores': result.dimension_scores,
                'suggestions': result.suggestions,
                'summary': result.summary
            }
            text = json.dumps(output, ensure_ascii=False, indent=2)
        else:
            text = f"""
╔══════════════════════════════════════════════════════════════╗
║                    小说综合评分报告                           ║
╚══════════════════════════════════════════════════════════════╝

【基本信息】
文件：{args.file}

【综合评分】
总分：{result.total_score}/100
评级：{result.writing_level}
AI痕迹度：{result.ai_degree}%

【各维度得分】
写作功底：{result.dimension_scores['writing']}/100
逻辑连贯：{result.dimension_scores['logic']}/100
伏笔回收：{result.dimension_scores['foreshadowing']}/100
可读性：{result.dimension_scores['readability']}/100
市场潜力：{result.dimension_scores['market_potential']}/100
人物塑造：{result.dimension_scores['character']}/100
情节张力：{result.dimension_scores['plot']}/100
节奏把控：{result.dimension_scores['pacing']}/100
文笔风格：{result.dimension_scores['style']}/100

【改进建议】
"""
            for suggestion in result.suggestions:
                text += f"{suggestion}\n"
            
            text += f"\n【总结】\n{result.summary}\n"
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"评分结果已保存到: {args.output}")
        else:
            print(text)
    
    except Exception as e:
        print(f"评分失败: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
