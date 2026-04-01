#!/usr/bin/env python3
"""
批量生成脚本
自动化生成章节提示词和质量检测
"""

import sys
from pathlib import Path
from agents.llm_content_generator import LLMContentGenerator
from tools.ai_detector import AIDetector

sys.path.insert(0, str(Path(__file__).parent))


def main():
    """主函数"""
    print("="*70)
    print(" "*20 + "《天机秘录》批量生成系统")
    print("="*70)
    
    # 初始化生成器
    generator = LLMContentGenerator()
    detector = AIDetector()
    
    # 批量生成第1-10章提示词
    print("\n【步骤1】生成章节提示词")
    print("-"*70)
    
    chapters = generator.generate_batch(1, 10)
    
    # 创建生成脚本
    script_path = Path(__file__).parent / "output" / "generate_all.sh"
    generator.create_generation_script(chapters, script_path)
    
    print("\n" + "="*70)
    print("批量生成准备完成！")
    print("="*70)
    print(f"\n提示词文件位置:")
    print(f"  {Path(__file__).parent / 'output' / 'prompts'}")
    print(f"\n生成脚本:")
    print(f"  {script_path}")
    print(f"\n使用方法:")
    print(f"  1. 查看提示词文件")
    print(f"  2. 将提示词发送给大模型")
    print(f"  3. 保存生成的内容到 output/generated_chapters/")
    print(f"  4. 运行质量检测")
    print("="*70)


if __name__ == '__main__':
    main()
