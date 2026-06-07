import os
import json
import sys
import importlib.util
from tqdm import tqdm

from tcm_kg_extract_info import extract_tcm_knowledge


# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))




def extract_zhongyao_to_json(input_dir="clawler/中药", output_dir="extract_information/中药_json", limit=None):
    """遍历中药目录，抽取知识并保存为JSON文件"""
    
    if not os.path.exists(input_dir):
        print(f"错误：输入目录 {input_dir} 不存在")
        return
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Alpaca 数据集列表
    alpaca_data = []
    
    txt_files = [f for f in os.listdir(input_dir) if f.endswith('.txt')]
    txt_files.sort()
    
    print(f"发现 {len(txt_files)} 个中药文件")
    
    if limit:
        txt_files = txt_files[:limit]
        print(f"准备抽取前 {limit} 个中药...")
    else:
        print(f"准备抽取全部 {len(txt_files)} 个中药...")
    
    success_count = 0
    fail_count = 0
    skip_count = 0
    
    for filename in tqdm(txt_files, desc="抽取进度", unit="个"):
        filepath = os.path.join(input_dir, filename)
        zhongyao_name = filename.replace('.txt', '')
        output_file = os.path.join(output_dir, f"{zhongyao_name}.json")
        
        # 跳过已存在的文件
        if os.path.exists(output_file):
            skip_count += 1
            continue
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
            
            if not text.strip():
                print(f"\n[SKIP] {zhongyao_name} 内容为空")
                continue
            
            result = extract_tcm_knowledge(text)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            # 添加到 Alpaca 数据集
            alpaca_item = {
                "instruction": "请帮我抽取一下内容的实体和关系",
                "input": text[:500] + "..." if len(text) > 500 else text,
                "output": json.dumps(result, ensure_ascii=False)
            }
            alpaca_data.append(alpaca_item)
            
            success_count += 1
            
        except Exception as e:
            fail_count += 1
            print(f"\n[FAIL] {zhongyao_name} - {e}")
    
    # 保存 Alpaca 数据集
    if alpaca_data:
        alpaca_file = os.path.join(output_dir, "alpaca_zhongyao_dataset.json")
        with open(alpaca_file, 'w', encoding='utf-8') as f:
            json.dump(alpaca_data, f, ensure_ascii=False, indent=2)
        print(f"\nAlpaca 数据集已保存到: {alpaca_file}")
    
    print(f"\n抽取完成！成功: {success_count} 个, 跳过: {skip_count} 个, 失败: {fail_count} 个")
    print(f"结果已保存到: {output_dir}/")


if __name__ == '__main__':
    extract_zhongyao_to_json(limit=3)
