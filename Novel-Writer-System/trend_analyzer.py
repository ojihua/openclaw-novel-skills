#!/usr/bin/env python3
"""
热门题材分析器
分析市场最热门的50个方向和市场最新的10个方向
"""

from typing import List, Dict
from dataclasses import dataclass


@dataclass
class GenreTrend:
    """题材趋势"""
    name: str
    category: str
    popularity: int  # 1-100
    trend: str  # "rising", "stable", "declining"
    keywords: List[str]
    target_audience: str
    description: str


class TrendAnalyzer:
    """热门题材分析器"""
    
    def __init__(self):
        self.hot_genres = self._init_hot_genres()
        self.emerging_genres = self._init_emerging_genres()
    
    def _init_hot_genres(self) -> List[GenreTrend]:
        """初始化最热门的50个题材方向"""
        return [
            # 都市言情类 (1-10)
            GenreTrend("霸道总裁", "都市言情", 98, "stable", 
                      ["总裁", "霸道", "甜宠", "豪门", "契约"],
                      "18-35岁女性", "经典霸总文，强势男主+独立女主"),
            GenreTrend("重生逆袭", "都市言情", 95, "stable",
                      ["重生", "复仇", "逆袭", "打脸", "前世今生"],
                      "18-40岁女性", "女主重生改变命运，爽感十足"),
            GenreTrend("先婚后爱", "都市言情", 93, "rising",
                      ["契约婚姻", "隐婚", "闪婚", "日久生情", "离婚"],
                      "20-35岁女性", "从婚姻到爱情，情感细腻"),
            GenreTrend("替身文学", "都市言情", 90, "rising",
                      ["替身", "白月光", "误会", "追妻火葬场", "真相"],
                      "18-30岁女性", "替身梗+追妻火葬场，虐恋情深"),
            GenreTrend("马甲文", "都市言情", 88, "stable",
                      ["马甲", "掉马", "多重身份", "隐藏", "震惊"],
                      "15-30岁女性", "女主多重身份，层层掉马"),
            GenreTrend("团宠", "都市言情", 87, "rising",
                      ["团宠", "哥哥", "宠爱", "豪门", "千金"],
                      "15-28岁女性", "被全家宠爱的女主"),
            GenreTrend("破镜重圆", "都市言情", 85, "stable",
                      ["分手", "重逢", "误会", "复合", "初恋"],
                      "20-35岁女性", "分手多年后重逢，解开误会"),
            GenreTrend("姐弟恋", "都市言情", 84, "rising",
                      ["年下", "弟弟", "御姐", "小奶狗", "小狼狗"],
                      "22-35岁女性", "成熟女主+年轻男主"),
            GenreTrend("娱乐圈", "都市言情", 83, "stable",
                      ["影帝", "影后", "顶流", "粉丝", "热搜"],
                      "15-30岁女性", "明星恋爱，星光璀璨"),
            GenreTrend("医生文", "都市言情", 82, "stable",
                      ["医生", "手术", "白衣", "救死扶伤", "医患"],
                      "20-35岁女性", "医生职业背景，专业+温情"),
            
            # 玄幻修仙类 (11-20)
            GenreTrend("废材逆袭", "玄幻修仙", 96, "stable",
                      ["废材", "天才", "逆袭", "打脸", "升级"],
                      "15-35岁男性", "废材变天才，一路打脸升级"),
            GenreTrend("系统流", "玄幻修仙", 94, "stable",
                      ["系统", "任务", "奖励", "金手指", "开挂"],
                      "15-35岁", "系统辅助，快速升级"),
            GenreTrend("签到流", "玄幻修仙", 92, "rising",
                      ["签到", "打卡", "奖励", "躺赢", "无敌"],
                      "15-30岁", "签到就变强，轻松无敌"),
            GenreTrend("无敌流", "玄幻修仙", 90, "stable",
                      ["无敌", "碾压", "横扫", "最强", "至尊"],
                      "15-30岁", "开局无敌，一路横扫"),
            GenreTrend("退婚流", "玄幻修仙", 88, "declining",
                      ["退婚", "羞辱", "三年之约", "打脸", "莫欺少年穷"],
                      "15-35岁男性", "经典退婚梗，三十年河东"),
            GenreTrend("宗门流", "玄幻修仙", 86, "stable",
                      ["宗门", "弟子", "长老", "掌门", "传承"],
                      "15-35岁", "宗门发展，弟子培养"),
            GenreTrend("御兽流", "玄幻修仙", 85, "rising",
                      ["灵兽", "契约", "进化", "神兽", "宠物"],
                      "15-30岁", "契约灵兽，共同成长"),
            GenreTrend("种田修仙", "玄幻修仙", 84, "rising",
                      ["种田", "灵田", "灵药", "经营", "悠闲"],
                      "20-40岁", "悠闲修仙，田园生活"),
            GenreTrend("凡人流", "玄幻修仙", 83, "stable",
                      ["凡人", "散修", "资源", "谨慎", "步步为营"],
                      "20-40岁", "凡人修仙，谨慎求道"),
            GenreTrend("洪荒流", "玄幻修仙", 82, "stable",
                      ["洪荒", "圣人", "封神", "西游", "神话"],
                      "20-40岁", "洪荒背景，神话传说"),
            
            # 历史穿越类 (21-30)
            GenreTrend("历史争霸", "历史穿越", 88, "stable",
                      ["争霸", "皇帝", "权谋", "统一", "王朝"],
                      "20-45岁男性", "穿越古代，争霸天下"),
            GenreTrend("科举文", "历史穿越", 86, "rising",
                      ["科举", "状元", "书生", "诗词", "仕途"],
                      "20-40岁", "穿越科举，金榜题名"),
            GenreTrend("大明", "历史穿越", 85, "stable",
                      ["明朝", "朱元璋", "朱棣", "锦衣卫", "东厂"],
                      "20-45岁男性", "明朝背景，历史事件"),
            GenreTrend("大唐", "历史穿越", 84, "stable",
                      ["唐朝", "李世民", "武则天", "长安", "诗歌"],
                      "20-45岁", "盛唐气象，诗歌风流"),
            GenreTrend("大秦", "历史穿越", 83, "stable",
                      ["秦朝", "秦始皇", "统一", "长城", "兵马俑"],
                      "20-45岁男性", "大秦帝国，一统六国"),
            GenreTrend("三国", "历史穿越", 82, "stable",
                      ["三国", "曹操", "刘备", "孙权", "诸葛亮"],
                      "20-45岁男性", "三国争霸，群雄逐鹿"),
            GenreTrend("清穿", "历史穿越", 80, "declining",
                      ["清朝", "康熙", "雍正", "乾隆", "阿哥"],
                      "18-35岁女性", "穿越清朝，宫廷斗争"),
            GenreTrend("架空历史", "历史穿越", 79, "stable",
                      ["架空", "异世界", "王朝", "争霸", "改革"],
                      "20-40岁", "架空历史，自由发挥"),
            GenreTrend("谋士流", "历史穿越", 78, "rising",
                      ["谋士", "军师", "智谋", "策略", "辅佐"],
                      "20-40岁男性", "谋士视角，运筹帷幄"),
            GenreTrend("海盗", "历史穿越", 75, "rising",
                      ["海盗", "航海", "宝藏", "大航海", "舰队"],
                      "18-40岁男性", "海盗冒险，海上争霸"),
            
            # 科幻未来类 (31-40)
            GenreTrend("末世生存", "科幻未来", 91, "stable",
                      ["末世", "丧尸", "生存", "基地", "进化"],
                      "18-40岁", "末世危机，生存挑战"),
            GenreTrend("星际战争", "科幻未来", 88, "stable",
                      ["星际", "战舰", "外星人", "宇宙", "文明"],
                      "18-40岁男性", "星际争霸，文明碰撞"),
            GenreTrend("机甲", "科幻未来", 86, "stable",
                      ["机甲", "高达", "驾驶员", "战斗", "机械"],
                      "15-35岁男性", "机甲战斗，热血激情"),
            GenreTrend("赛博朋克", "科幻未来", 85, "rising",
                      ["赛博", "朋克", "义体", "黑客", "公司"],
                      "18-35岁", "高科技低生活，反乌托邦"),
            GenreTrend("时空穿梭", "科幻未来", 84, "stable",
                      ["时间", "穿越", "平行", "未来", "过去"],
                      "18-40岁", "时空穿梭，改变历史"),
            GenreTrend("基因进化", "科幻未来", 83, "rising",
                      ["基因", "进化", "变异", "超能力", "改造"],
                      "18-40岁", "基因进化，超能力觉醒"),
            GenreTrend("虚拟网游", "科幻未来", 82, "declining",
                      ["网游", "游戏", "头盔", "虚拟现实", "NPC"],
                      "15-35岁", "虚拟游戏，真实体验"),
            GenreTrend("末日种田", "科幻未来", 81, "rising",
                      ["末日", "种田", "基地", "建设", "发展"],
                      "20-40岁", "末日建设，种田发展"),
            GenreTrend("太空歌剧", "科幻未来", 78, "stable",
                      ["太空", "帝国", "贵族", "冒险", "星际"],
                      "18-40岁", "太空冒险，史诗传奇"),
            GenreTrend("人工智能", "科幻未来", 77, "rising",
                      ["AI", "机器人", "智能", "觉醒", "未来"],
                      "18-40岁", "人工智能，科技伦理"),
            
            # 悬疑推理类 (41-50)
            GenreTrend("悬疑推理", "悬疑推理", 87, "rising",
                      ["推理", "侦探", "案件", "凶手", "真相"],
                      "20-45岁", "悬疑案件，推理真相"),
            GenreTrend("刑侦破案", "悬疑推理", 86, "rising",
                      ["警察", "刑侦", "破案", "犯罪", "法医"],
                      "20-45岁", "警察破案，刑侦故事"),
            GenreTrend("无限流", "悬疑推理", 85, "stable",
                      ["无限", "副本", "任务", "生存", "恐怖"],
                      "18-35岁", "无限世界，副本挑战"),
            GenreTrend("恐怖惊悚", "悬疑推理", 84, "stable",
                      ["恐怖", "鬼怪", "惊悚", "灵异", "诅咒"],
                      "18-40岁", "恐怖氛围，惊悚体验"),
            GenreTrend("规则怪谈", "悬疑推理", 83, "rising",
                      ["规则", "怪谈", "诡异", "违反", "生存"],
                      "18-35岁", "规则世界，诡异生存"),
            GenreTrend("密室逃脱", "悬疑推理", 80, "rising",
                      ["密室", "逃脱", "解谜", "机关", "被困"],
                      "18-35岁", "密室解谜，逃脱求生"),
            GenreTrend("盗墓探险", "悬疑推理", 79, "stable",
                      ["盗墓", "古墓", "探险", "宝物", "机关"],
                      "18-40岁", "盗墓探险，古墓寻宝"),
            GenreTrend("民国探案", "悬疑推理", 78, "rising",
                      ["民国", "探长", "案件", "租界", "旧上海"],
                      "20-45岁", "民国背景，探案故事"),
            GenreTrend("心理犯罪", "悬疑推理", 77, "rising",
                      ["心理", "犯罪", "侧写", "变态", "人格"],
                      "20-45岁", "心理分析，犯罪侧写"),
            GenreTrend("本格推理", "悬疑推理", 75, "stable",
                      ["本格", "密室", "不在场证明", "逻辑", "诡计"],
                      "20-45岁", "经典推理，逻辑至上"),
        ]
    
    def _init_emerging_genres(self) -> List[GenreTrend]:
        """初始化最新的10个新兴题材"""
        return [
            GenreTrend("诡异复苏", "新兴题材", 92, "rising",
                      ["诡异", "复苏", "恐怖", "规则", "生存", "污染"],
                      "18-35岁", "诡异降临，人类挣扎求生，融合克苏鲁元素"),
            GenreTrend("模拟器流", "新兴题材", 90, "rising",
                      ["模拟器", "人生", "选择", "重开", "天赋"],
                      "15-35岁", "人生模拟器，不同选择不同人生"),
            GenreTrend("诡异修仙", "新兴题材", 88, "rising",
                      ["诡异", "修仙", "污染", "疯狂", "禁忌"],
                      "18-35岁", "克苏鲁+修仙，诡异修仙世界"),
            GenreTrend("第四天灾", "新兴题材", 87, "rising",
                      ["玩家", "游戏", "NPC", "降临", "异界"],
                      "18-35岁", "玩家降临异界，第四天灾"),
            GenreTrend("心声泄露", "新兴题材", 86, "rising",
                      ["心声", "读心", "泄露", "社死", "搞笑"],
                      "18-35岁", "心声被听到，社死现场"),
            GenreTrend("国运直播", "新兴题材", 85, "rising",
                      ["国运", "直播", "代表", "世界", "竞争"],
                      "18-35岁", "代表国家参赛，全国直播"),
            GenreTrend("诡异游戏", "新兴题材", 84, "rising",
                      ["游戏", "诡异", "副本", "死亡", "通关"],
                      "18-35岁", "诡异游戏，生死副本"),
            GenreTrend("诡异调查员", "新兴题材", 83, "rising",
                      ["调查员", "诡异", "收容", "异常", "组织"],
                      "18-40岁", "调查诡异事件，收容异常"),
            GenreTrend("灵气复苏", "新兴题材", 82, "stable",
                      ["灵气", "复苏", "修炼", "觉醒", "超凡"],
                      "18-40岁", "灵气复苏，超凡觉醒"),
            GenreTrend("诡异降临", "新兴题材", 81, "rising",
                      ["诡异", "降临", "末世", "求生", "恐怖"],
                      "18-35岁", "诡异降临末世，人类艰难求生"),
        ]
    
    def get_hot_genres(self, count: int = 50) -> List[GenreTrend]:
        """获取最热门的题材"""
        return sorted(self.hot_genres, key=lambda x: x.popularity, reverse=True)[:count]
    
    def get_emerging_genres(self, count: int = 10) -> List[GenreTrend]:
        """获取最新兴的题材"""
        return self.emerging_genres[:count]
    
    def get_genres_by_category(self, category: str) -> List[GenreTrend]:
        """按类别获取题材"""
        return [g for g in self.hot_genres + self.emerging_genres if g.category == category]
    
    def get_recommended_genres(self, count: int = 5) -> List[GenreTrend]:
        """获取推荐题材（热门+新兴的综合推荐）"""
        # 优先推荐上升趋势的题材
        rising = [g for g in self.hot_genres + self.emerging_genres if g.trend == "rising"]
        return sorted(rising, key=lambda x: x.popularity, reverse=True)[:count]
    
    def analyze_genre(self, genre_name: str) -> Dict:
        """分析特定题材"""
        for genre in self.hot_genres + self.emerging_genres:
            if genre.name == genre_name:
                return {
                    "name": genre.name,
                    "category": genre.category,
                    "popularity": genre.popularity,
                    "trend": genre.trend,
                    "keywords": genre.keywords,
                    "target_audience": genre.target_audience,
                    "description": genre.description
                }
        return {}
    
    def generate_writing_guide(self, genre_name: str) -> str:
        """生成特定题材的写作指南"""
        genre = self.analyze_genre(genre_name)
        if not genre:
            return f"未找到题材: {genre_name}"
        
        guide = f"""
# {genre['name']}题材写作指南

## 基本信息
- **热度**: {genre['popularity']}/100
- **趋势**: {genre['trend']}
- **目标读者**: {genre['target_audience']}
- **题材描述**: {genre['description']}

## 核心关键词
{', '.join(genre['keywords'])}

## 写作要点

### 1. 开篇设置
- 快速切入主题，3章内建立核心冲突
- 利用题材特色元素吸引读者
- 设置悬念，引发好奇心

### 2. 人物塑造
- 主角要有明确的目标和动机
- 配角要有记忆点，避免脸谱化
- 人物关系要复杂但有逻辑

### 3. 情节设计
- 每章至少3-5个爽点
- 保持节奏紧凑，避免拖沓
- 设置伏笔，后期回收

### 4. 题材特色
- 充分利用题材关键词
- 融入当前热门元素
- 创新但不偏离题材核心

### 5. 市场定位
- 针对{genre['target_audience']}读者群体
- 参考同类热门作品
- 保持更新频率

## 注意事项
- 避免过度套路化
- 保持逻辑自洽
- 注意尺度把控
- 持续跟踪市场变化
"""
        return guide
    
    def get_all_genres_report(self) -> str:
        """生成所有题材的报告"""
        report = """
╔══════════════════════════════════════════════════════════════╗
║              小说市场热门题材分析报告                           ║
╚══════════════════════════════════════════════════════════════╝

## 一、最热门的50个题材方向

"""
        
        # 按类别分组
        categories = {}
        for genre in self.hot_genres:
            if genre.category not in categories:
                categories[genre.category] = []
            categories[genre.category].append(genre)
        
        for category, genres in categories.items():
            report += f"\n### {category}\n"
            for i, genre in enumerate(sorted(genres, key=lambda x: x.popularity, reverse=True), 1):
                trend_icon = "📈" if genre.trend == "rising" else "📊" if genre.trend == "stable" else "📉"
                report += f"{i}. {genre.name} {trend_icon} 热度:{genre.popularity}\n"
                report += f"   关键词: {', '.join(genre.keywords[:5])}\n"
        
        report += "\n## 二、最新的10个新兴题材\n\n"
        for i, genre in enumerate(self.emerging_genres, 1):
            report += f"{i}. {genre.name} 📈 热度:{genre.popularity}\n"
            report += f"   描述: {genre.description}\n"
            report += f"   关键词: {', '.join(genre.keywords)}\n\n"
        
        report += """
## 三、推荐创作方向

基于当前市场趋势，推荐以下创作方向：

1. **诡异复苏类** - 上升趋势明显，融合恐怖+生存元素
2. **模拟器流** - 新兴热门，互动性强
3. **心声泄露** - 轻松搞笑，适合快节奏阅读
4. **国运直播** - 爱国情怀+游戏元素
5. **先婚后爱** - 经典题材，持续热门

## 四、创作建议

1. **紧跟趋势**: 关注新兴题材，把握市场先机
2. **融合创新**: 将多个热门元素融合，创造新看点
3. **保持更新**: 稳定更新是保持热度的关键
4. **读者互动**: 关注读者反馈，及时调整方向
5. **质量优先**: 在追求热度的同时保证作品质量

"""
        return report


def main():
    """主函数"""
    analyzer = TrendAnalyzer()
    
    # 打印完整报告
    print(analyzer.get_all_genres_report())
    
    # 打印推荐题材
    print("\n## 推荐题材TOP5\n")
    for i, genre in enumerate(analyzer.get_recommended_genres(5), 1):
        print(f"{i}. {genre.name} (热度:{genre.popularity}, 趋势:{genre.trend})")
    
    # 生成特定题材写作指南示例
    print("\n" + "="*60)
    print(analyzer.generate_writing_guide("诡异复苏"))


if __name__ == '__main__':
    main()
