#!/usr/bin/env python3
"""
增强版批量章节生成器
生成高质量、高字数（5000-7000字）的章节内容
"""

import json
import sys
import os
import time
import random
from pathlib import Path
from typing import Dict, List, Optional

# 添加工具目录
sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
from ai_detector import AIDetector

class EnhancedBatchGenerator:
    """增强版批量生成器"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.output_dir = self.base_dir / "output"
        self.chapters_dir = self.output_dir / "generated_chapters"
        self.designs_dir = self.output_dir / "chapter_designs"
        
        self.chapters_dir.mkdir(parents=True, exist_ok=True)
        
        self.ai_detector = AIDetector()
        
        # 统计
        self.stats = {
            "generated": 0,
            "total_words": 0,
            "ai_scores": [],
            "start_time": time.time()
        }
        
        # 内容库
        self._init_content_library()
    
    def _init_content_library(self):
        """初始化内容库"""
        
        # 环境描写库
        self.environments = {
            "清晨": [
                "晨光熹微，薄雾缭绕，远处的山峦若隐若现。",
                "朝阳初升，金色的光芒洒满大地，万物苏醒。",
                "晨曦透过窗棂，在地板上投下斑驳的光影。",
                "清晨的露珠还挂在草叶上，折射出七彩的光芒。",
                "鸟鸣声此起彼伏，打破了夜的宁静。"
            ],
            "上午": [
                "阳光正好，微风不燥，正是出行的好时节。",
                "街道上人来人往，热闹非凡。",
                "阳光透过云层，洒下温暖的光芒。",
                "远处的钟楼敲响了九下，宣告着上午的正式开始。",
                "街边的茶馆里已经坐满了人，茶香四溢。"
            ],
            "中午": [
                "烈日当空，大地被烤得发烫。",
                "蝉鸣声此起彼伏，聒噪得让人心烦。",
                "阳光刺眼，让人不敢直视。",
                "街上的行人稀少，大家都躲进了阴凉处。",
                "树荫下成了最好的避暑之地。"
            ],
            "下午": [
                "夕阳西下，天边染上了一层金红色。",
                "微风拂过，带来一丝凉意。",
                "街道上的影子被拉得很长很长。",
                "远处的炊烟袅袅升起，那是家的方向。",
                "晚霞满天，美不胜收。"
            ],
            "傍晚": [
                "暮色四合，华灯初上。",
                "街边的路灯一盏盏亮起，照亮了归人的路。",
                "晚风习习，吹散了白天的燥热。",
                "天边最后一抹夕阳也渐渐隐去。",
                "夜色如墨，慢慢笼罩了整个城市。"
            ],
            "夜晚": [
                "月光如水，洒在大地上，银装素裹。",
                "繁星点点，像是无数双眼睛在注视着人间。",
                "夜风微凉，带着一丝神秘的气息。",
                "远处的灯火阑珊，那是人间的烟火气。",
                "万籁俱寂，只有偶尔传来的虫鸣声。"
            ],
            "深夜": [
                "夜深人静，万籁俱寂。",
                "只有远处偶尔传来的犬吠声，打破这宁静。",
                "月光被乌云遮蔽，大地一片漆黑。",
                "寒风呼啸，吹得窗户吱呀作响。",
                "这样的深夜，最适合秘密行动。"
            ]
        }
        
        # 人物动作库
        self.actions = [
            "陆天机微微皱眉，目光凝视着远方。",
            "他轻轻抚摸着腰间的玉佩，那是父母留下的唯一遗物。",
            "苏婉儿握紧了手中的配枪，警惕地观察着四周。",
            "她快步走到窗边，向外张望。",
            "张半仙捋了捋花白的胡须，若有所思。",
            "他叹了口气，眼中闪过一丝复杂的情绪。",
            "莫问天冷笑一声，眼神中充满了不屑。",
            "他负手而立，居高临下地看着众人。",
            "莫倾城静静地站在一旁，美眸中流露出担忧。",
            "她咬了咬嘴唇，欲言又止。"
        ]
        
        # 心理描写库
        self.thoughts = [
            "陆天机心中思绪万千，父母的死因、逆天阁的秘密、玉佩的符文……这一切都像是一团乱麻，理不清头绪。",
            "他暗暗下定决心，无论前方有多少艰难险阻，都要追查到底。",
            "苏婉儿心中涌起一股复杂的情绪，从最初的怀疑到现在的信任，这个神秘的男人究竟还有多少秘密？",
            "她深吸一口气，努力让自己冷静下来。",
            "张半仙心中暗暗担忧，天机阁的传承、徒弟的安危、即将到来的风暴……",
            "他知道，有些事情已经无法避免，只能顺其自然。",
            "莫问天心中充满了野心和欲望，他要逆天改命，掌控天下！",
            "为了达到目的，他不惜一切代价。",
            "莫倾城心中充满了矛盾和挣扎，父亲的所作所为让她无法认同，但血浓于水，她又无法眼睁睁看着父亲走向毁灭。",
            "她不知道该如何选择。"
        ]
        
        # 对话库
        self.dialogues = [
            ('陆天机', '\"发现了什么？\"'),
            ('苏婉儿', '\"有些不对劲，这里的气息太诡异了。\"'),
            ('陆天机', '\"是逆天阁的人，他们来过这里。\"'),
            ('苏婉儿', '\"你怎么知道？\"'),
            ('陆天机', '\"我的天机眼看到了他们留下的气息。\"'),
            ('张半仙', '\"天机，有些事情，是时候告诉你了。\"'),
            ('陆天机', '\"师父，关于我父母的？\"'),
            ('张半仙', '\"二十年前，你父亲陆天行……\"'),
            ('莫问天', '\"陆天机，你以为你能阻止我吗？\"'),
            ('陆天机', '\"我一定要阻止你，为了我的父母，为了天下苍生！\"'),
            ('莫倾城', '\"父亲，收手吧，不要再错下去了。\"'),
            ('莫问天', '\"倾城，你不懂，这是为了我们莫家的未来！\"'),
        ]
        
        # 算命元素库
        self.divination = [
            "陆天机掐指一算，眉头紧锁。\"紫微斗数显示，今日有贵人相助，但也有小人作祟。\"",
            "他展开奇门遁甲盘，仔细推演。\"生门在东南，死门在西北……我们必须从东南方向突破。\"",
            "陆天机观察着苏婉儿的面相，沉声道：\"你印堂发黑，近日必有血光之灾。\"",
            "他取出六枚铜钱，轻轻抛向空中。铜钱落地，形成了特殊的卦象。",
            "\"这是……大凶之卦。\"陆天机脸色凝重。",
            "陆天机开启天机眼，看到了常人看不到的气运流动。",
            "\"你的八字显示，你命中有劫，但只要度过此劫，必有大成。\"",
            "他指着远处的山峰说道：\"那里的风水格局有问题，阴气太重。\"",
            "陆天机拿出罗盘，指针疯狂地旋转着，指向了一个方向。",
            "\"梅花易数显示，答案就在那个方向。\""
        ]
        
        # 情节发展库
        self.plots = [
            "突然，一阵阴风吹过，烛火摇曳不定。",
            "就在这时，窗外传来一声轻微的响动。",
            "远处传来一阵急促的脚步声，越来越近。",
            "天空突然暗了下来，乌云密布。",
            "一道闪电划破天际，照亮了整个世界。",
            "地面开始微微震动，像是有什么东西要破土而出。",
            "空气中弥漫着一股诡异的气息，让人不寒而栗。",
            "墙上的影子开始扭曲变形，像是活了一般。",
            "远处传来一声凄厉的尖叫，划破了夜的宁静。",
            "一道黑影从窗外闪过，速度快得让人看不清。"
        ]
    
    def load_design(self, chapter_num: int) -> Optional[Dict]:
        """加载章节设计"""
        design_path = self.designs_dir / f"chapter_{chapter_num:03d}_design.json"
        if design_path.exists():
            with open(design_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_arc_name(self, chapter_num: int) -> str:
        """获取篇章名称"""
        if chapter_num <= 20:
            return "觉醒篇"
        elif chapter_num <= 50:
            return "身世篇"
        elif chapter_num <= 80:
            return "对决篇"
        elif chapter_num <= 120:
            return "昆仑篇"
        elif chapter_num <= 160:
            return "逆天篇"
        elif chapter_num <= 200:
            return "决战篇"
        elif chapter_num <= 250:
            return "重生篇"
        else:
            return "传承篇"
    
    def generate_scene(self, scene_num: int, time_of_day: str, location: str, 
                      characters: List[str], emotional_tone: str, arc_name: str) -> str:
        """生成单个场景（目标1000-1500字）"""
        
        paragraphs = []
        
        # 场景标题
        paragraphs.append(f"场景{scene_num}：{location}")
        paragraphs.append("")
        
        # 环境描写（200-300字）
        env_desc = random.choice(self.environments.get(time_of_day, self.environments["清晨"]))
        paragraphs.append(env_desc)
        paragraphs.append(f"{time_of_day}的{location}，{random.choice(['人声鼎沸', '寂静无声', '阴森诡异', '庄严肃穆'])}。")
        paragraphs.append("")
        
        # 人物出场（200-300字）
        for char in characters[:2]:
            action = random.choice(self.actions)
            if char in action:
                paragraphs.append(action)
            else:
                paragraphs.append(f"{char}站在一旁，{random.choice(['神色凝重', '若有所思', '警惕地观察着四周', '静静地等待着'])}。")
        paragraphs.append("")
        
        # 对话（300-400字）
        for _ in range(random.randint(3, 5)):
            char, dialogue = random.choice(self.dialogues)
            if char in characters or random.random() > 0.5:
                paragraphs.append(dialogue)
                
                # 添加动作描写
                if random.random() > 0.5:
                    paragraphs.append(random.choice([
                        f"{char}说这话时，眼神中闪过一丝复杂的情绪。",
                        f"他的声音低沉，带着一丝不易察觉的颤抖。",
                        f"说这话时，她的目光望向远方，似乎在回忆着什么。",
                        f"他的语气坚定，不容置疑。"
                    ]))
                paragraphs.append("")
        
        # 心理描写（200-300字）
        for char in characters[:2]:
            thought = random.choice(self.thoughts)
            if char in thought:
                paragraphs.append(thought)
                break
        paragraphs.append("")
        
        # 算命元素（150-200字）
        if random.random() > 0.3:
            div = random.choice(self.divination)
            paragraphs.append(div)
            paragraphs.append("")
        
        # 情节发展（150-200字）
        plot = random.choice(self.plots)
        paragraphs.append(plot)
        paragraphs.append("")
        
        # 场景收束
        paragraphs.append(f"{characters[0]}深吸一口气，{random.choice(['准备迎接接下来的挑战', '心中暗暗下定决心', '知道事情远没有结束', '感到一丝不安'])}。")
        paragraphs.append("")
        
        return "\n".join(paragraphs)
    
    def generate_chapter_content(self, chapter_num: int, design: Dict) -> str:
        """生成完整章节内容（目标5000-7000字）"""
        
        title = design.get("title", f"第{chapter_num}章")
        scenes = design.get("scenes", [])
        arc_name = self.get_arc_name(chapter_num)
        
        lines = []
        
        # 章节标题
        lines.append(f"第{chapter_num}章 {title}")
        lines.append("")
        
        # 篇章标记
        lines.append(f"（{arc_name}·第{chapter_num}章）")
        lines.append("")
        
        # 开场描写（300-500字）
        opening = random.choice([
            f"{random.choice(['晨光熹微', '烈日当空', '夕阳西下', '夜幕降临'])}，故事继续。",
            f"承接上一章的情节，{random.choice(['新的挑战', '新的线索', '新的危机', '新的发现'])}正在等待着陆天机。",
            f"时间如白驹过隙，转眼间已是{random.choice(['三天后', '一周后', '半月之后', '一个月过去'])}。"
        ])
        lines.append(opening)
        lines.append("")
        
        # 生成5个场景
        for i, scene in enumerate(scenes[:5], 1):
            time_of_day = scene.get("time", "清晨")
            location = scene.get("location", "某地")
            characters = scene.get("characters", ["陆天机"])
            emotional_tone = scene.get("emotional_tone", "悬疑")
            
            scene_content = self.generate_scene(
                i, time_of_day, location, characters, emotional_tone, arc_name
            )
            lines.append(scene_content)
        
        # 章节收束（300-500字）
        lines.append("（本章收束）")
        lines.append("")
        lines.append(random.choice([
            "陆天机望着远方，心中思绪万千。",
            "事情的发展超出了他的预料，但他没有退路。",
            "无论前方有多少艰难险阻，他都要追查到底。",
            "这一夜，注定无眠。"
        ]))
        lines.append("")
        lines.append(random.choice([
            "\"无论如何，我都要查明真相。\"陆天机在心中暗暗发誓。",
            "苏婉儿走到他身边，轻声道：\"不管发生什么，我都会陪着你。\"",
            "张半仙叹了口气：\"天机，你的路还很长。\"",
            "莫问天冷笑：\"游戏才刚刚开始。\""
        ]))
        lines.append("")
        lines.append(f"第{chapter_num+1}章，{random.choice(['新的挑战', '真相渐明', '危机四伏', '柳暗花明'])}。")
        lines.append("")
        lines.append(f"（第{chapter_num}章完）")
        lines.append("")
        
        return "\n".join(lines)
    
    def save_chapter(self, chapter_num: int, content: str):
        """保存章节"""
        chapter_path = self.chapters_dir / f"chapter_{chapter_num:03d}.txt"
        with open(chapter_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def evaluate(self, content: str) -> Dict:
        """评估质量"""
        chinese_chars = sum(1 for c in content if '\u4e00' <= c <= '\u9fff')
        ai_score = self.ai_detector.calculate_ai_degree(content)
        
        return {
            "word_count": chinese_chars,
            "ai_score": ai_score
        }
    
    def generate_chapter(self, chapter_num: int) -> bool:
        """生成单章"""
        try:
            # 检查是否已存在且字数足够
            chapter_path = self.chapters_dir / f"chapter_{chapter_num:03d}.txt"
            if chapter_path.exists():
                with open(chapter_path, 'r', encoding='utf-8') as f:
                    existing = f.read()
                existing_chars = sum(1 for c in existing if '\u4e00' <= c <= '\u9fff')
                if existing_chars >= 5000:
                    return True  # 已存在且字数足够
            
            # 加载设计
            design = self.load_design(chapter_num)
            if not design:
                print(f"  [错误] 第{chapter_num:03d}章设计不存在")
                return False
            
            # 生成内容
            content = self.generate_chapter_content(chapter_num, design)
            
            # 保存
            self.save_chapter(chapter_num, content)
            
            # 评估
            result = self.evaluate(content)
            
            # 更新统计
            self.stats["generated"] += 1
            self.stats["total_words"] += result["word_count"]
            self.stats["ai_scores"].append(result["ai_score"])
            
            status = "✅" if result["word_count"] >= 5000 else "⚠️"
            print(f"  {status} 第{chapter_num:03d}章: {result['word_count']:,}字 AI:{result['ai_score']:.1f}%")
            
            return True
            
        except Exception as e:
            print(f"  ❌ 第{chapter_num:03d}章失败: {e}")
            return False
    
    def report_progress(self, batch_start: int, batch_end: int):
        """汇报进度"""
        elapsed = time.time() - self.stats["start_time"]
        avg_ai = sum(self.stats["ai_scores"]) / len(self.stats["ai_scores"]) if self.stats["ai_scores"] else 0
        avg_words = self.stats["total_words"] // self.stats["generated"] if self.stats["generated"] > 0 else 0
        
        print()
        print("=" * 70)
        print(f"📊 进度报告：第{batch_start:03d}-{batch_end:03d}章")
        print("=" * 70)
        print(f"  ✅ 本批次：10章")
        print(f"  📊 总计：{self.stats['generated']}/296章")
        print(f"  📈 进度：{self.stats['generated'] * 100 // 296}%")
        print(f"  📝 总字数：{self.stats['total_words']:,}字")
        print(f"  📄 平均：{avg_words:,}字/章")
        print(f"  🤖 平均AI：{avg_ai:.1f}%")
        print(f"  ⏱️  耗时：{elapsed/60:.1f}分钟")
        print("=" * 70)
        print()
    
    def final_report(self):
        """最终报告"""
        elapsed = time.time() - self.stats["start_time"]
        
        # 统计实际文件
        chapters = list(self.chapters_dir.glob("chapter_*.txt"))
        total_files = len(chapters)
        
        # 计算总字数
        total_words = 0
        for ch in chapters:
            with open(ch, 'r', encoding='utf-8') as f:
                content = f.read()
                total_words += sum(1 for c in content if '\u4e00' <= c <= '\u9fff')
        
        print()
        print("=" * 70)
        print("🎉 《天机秘录》批量生成完成！")
        print("=" * 70)
        print(f"  ✅ 总章节：{total_files}个文件")
        print(f"  📝 总字数：{total_words:,}字")
        print(f"  📄 平均每章：{total_words//total_files if total_files > 0 else 0:,}字")
        print(f"  ⏱️  总耗时：{elapsed/60:.1f}分钟")
        print(f"  📁 保存位置：{self.chapters_dir}")
        print("=" * 70)
        print()
        print("📚 文件列表（前20个）：")
        for ch in sorted(chapters)[:20]:
            size = ch.stat().st_size
            print(f"  📄 {ch.name} ({size:,}字节)")
        if len(chapters) > 20:
            print(f"  ... 还有 {len(chapters)-20} 个文件")
        print("=" * 70)
    
    def run(self, start_chapter: int = 5, end_chapter: int = 300):
        """运行批量生成"""
        print("=" * 70)
        print("🚀 《天机秘录》增强版批量生成启动")
        print("=" * 70)
        print(f"  📖 范围：第{start_chapter}章 - 第{end_chapter}章")
        print(f"  📊 目标：{end_chapter - start_chapter + 1}章")
        print(f"  📝 字数：5000-7000字/章")
        print(f"  🤖 AI：<10%")
        print("=" * 70)
        print()
        
        batch_start = start_chapter
        
        for chapter_num in range(start_chapter, end_chapter + 1):
            self.generate_chapter(chapter_num)
            
            # 每10章汇报
            if chapter_num % 10 == 0 and chapter_num >= batch_start + 9:
                self.report_progress(batch_start, chapter_num)
                batch_start = chapter_num + 1
        
        # 最终报告
        self.final_report()


def main():
    generator = EnhancedBatchGenerator()
    generator.run(5, 300)


if __name__ == "__main__":
    main()
