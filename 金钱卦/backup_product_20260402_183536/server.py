"""
易经金钱卦后端服务
使用 RAG 技术检索易经数据库，结合大模型生成个性化卦象解释
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
from typing import Dict, List, Optional
import re

# 尝试导入大模型 SDK
try:
    import dashscope
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False
    print("警告：未安装 dashscope，将使用模拟响应")

# 尝试导入 dotenv 支持
try:
    from dotenv import load_dotenv
    load_dotenv()  # 加载 .env 文件
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

app = Flask(__name__, static_folder='')
CORS(app)  # 允许跨域请求

# 添加首页路由（在 app.run() 之前定义）
@app.route('/')
def serve_index():
    """提供首页"""
    return send_from_directory('.', 'index.html')

# 加载易经数据库
def load_yijing_database():
    db_path = os.path.join(os.path.dirname(__file__), 'yiJingDB.json')
    with open(db_path, 'r', encoding='utf-8') as f:
        return json.load(f)

YIJING_DB = load_yijing_database()

# API Key 配置（优先从 .env 文件读取，如果环境变量已设置则使用环境变量）
# 重新加载 .env 文件以确保读取最新值
if os.path.exists(os.path.join(os.path.dirname(__file__), '.env')):
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), '.env'), override=True)
    print("[INFO] 已重新加载 .env 文件")

DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY', '')
print(f"[INFO] API Key 前缀：{DASHSCOPE_API_KEY[:15] if DASHSCOPE_API_KEY else 'None'}...")

def retrieve_hexagram_info(hexagram_id: int) -> Optional[Dict]:
    """从数据库中检索卦象信息"""
    # 首先尝试从 yiJingDB.json 查找
    for hexagram in YIJING_DB.get('hexagrams', []):
        if hexagram.get('id') == hexagram_id:
            return hexagram
    
    # 如果 yiJingDB.json 中没有，尝试从 hexagrams.json 查找简化数据
    hexagrams_json_path = os.path.join(os.path.dirname(__file__), 'hexagrams.json')
    if os.path.exists(hexagrams_json_path):
        try:
            with open(hexagrams_json_path, 'r', encoding='utf-8') as f:
                hexagrams_data = json.load(f)
                # hexagrams.json 的格式可能是 {"1": {...}, "2": {...}}
                if str(hexagram_id) in hexagrams_data:
                    return hexagrams_data[str(hexagram_id)]
        except Exception as e:
            print(f"加载 hexagrams.json 失败：{e}")
    
    # 如果都没有，使用 64 卦标准数据生成基础信息
    return generate_standard_hexagram_info(hexagram_id)

def generate_standard_hexagram_info(hexagram_id: int) -> Dict:
    """生成 64 卦的标准基础信息"""
    # 64 卦标准数据（卦名和符号）
    standard_hexagrams = {
        1: ("乾为天", "䷀"), 2: ("坤为地", "䷁"), 3: ("水雷屯", "䷂"), 4: ("山水蒙", "䷃"),
        5: ("水天需", "䷄"), 6: ("天水讼", "䷅"), 7: ("地水师", "䷆"), 8: ("水地比", "䷇"),
        9: ("风天小畜", "䷈"), 10: ("天泽履", "䷉"), 11: ("地天泰", "䷊"), 12: ("天地否", "䷋"),
        13: ("天火同人", "䷌"), 14: ("火天大有", "䷍"), 15: ("地山谦", "䷎"), 16: ("雷地豫", "䷏"),
        17: ("泽雷随", "䷐"), 18: ("山风蛊", "䷑"), 19: ("地泽临", "䷒"), 20: ("风地观", "䷓"),
        21: ("火雷噬嗑", "䷔"), 22: ("山火贲", "䷕"), 23: ("山地剥", "䷖"), 24: ("地雷复", "䷗"),
        25: ("天雷无妄", "䷘"), 26: ("山天大畜", "䷙"), 27: ("山雷颐", "䷚"), 28: ("泽风大过", "䷛"),
        29: ("坎为水", "䷜"), 30: ("离为火", "䷝"), 31: ("泽山咸", "䷞"), 32: ("雷风恒", "䷟"),
        33: ("天山遁", "䷠"), 34: ("雷天大壮", "䷡"), 35: ("火地晋", "䷢"), 36: ("地火明夷", "䷣"),
        37: ("风火家人", "䷤"), 38: ("火泽睽", "䷥"), 39: ("水山蹇", "䷦"), 40: ("雷水解", "䷧"),
        41: ("山泽损", "䷨"), 42: ("风雷益", "䷩"), 43: ("泽天夬", "䷪"), 44: ("天风姤", "䷫"),
        45: ("泽地萃", "䷬"), 46: ("地风升", "䷭"), 47: ("泽水困", "䷮"), 48: ("水风井", "䷯"),
        49: ("泽火革", "䷰"), 50: ("火风鼎", "䷱"), 51: ("震为雷", "䷲"), 52: ("艮为山", "䷳"),
        53: ("风山渐", "䷴"), 54: ("雷泽归妹", "䷵"), 55: ("雷火丰", "䷶"), 56: ("火山旅", "䷷"),
        57: ("巽为风", "䷸"), 58: ("兑为泽", "䷹"), 59: ("风水涣", "䷺"), 60: ("水泽节", "䷻"),
        61: ("风泽中孚", "䷼"), 62: ("雷山小过", "䷽"), 63: ("水火既济", "䷾"), 64: ("火水未济", "䷿")
    }
    
    if hexagram_id < 1 or hexagram_id > 64:
        return {
            'id': hexagram_id,
            'name': f'卦象{hexagram_id}',
            'symbol': '䷀',
            'keywords': ['基础'],
            'interpretation': '此卦象的详细解释正在完善中。'
        }
    
    name, symbol = standard_hexagrams[hexagram_id]
    return {
        'id': hexagram_id,
        'name': name,
        'symbol': symbol,
        'keywords': ['易经', '64 卦'],
        'interpretation': f'{name}的详细解释正在完善中。此卦象征{symbol}，需要结合具体情况进行分析。'
    }

def retrieve_similar_keywords(keywords: List[str], top_k: int = 3) -> List[Dict]:
    """根据关键词检索相关卦象"""
    results = []
    for hexagram in YIJING_DB['hexagrams']:
        match_count = sum(1 for kw in keywords if kw in hexagram['keywords'])
        if match_count > 0:
            results.append({
                'hexagram': hexagram,
                'score': match_count
            })
    
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]

def generate_ai_interpretation(
    hexagram_info: Dict,
    question: str,
    question_type: str,
    changing_hexagram: Optional[Dict] = None
) -> str:
    """
    使用大模型生成个性化卦象解释
    使用阿里云通义千问（DashScope）
    """
    
    if not DASHSCOPE_AVAILABLE or not DASHSCOPE_API_KEY:
        print("[INFO] DashScope 不可用，使用 fallback 模式")
        return generate_fallback_interpretation(hexagram_info, question, question_type, changing_hexagram)
    
    # 设置 API Key
    dashscope.api_key = DASHSCOPE_API_KEY
    
    # 检查是否有完整的易经数据
    has_full_data = 'originalText' in hexagram_info
    
    if has_full_data:
        # 构建完整提示词
        has_changing = changing_hexagram is not None
        
        # 构建变卦信息部分
        changing_info = ""
        if has_changing:
            changing_info = f"""【变卦信息】
变卦：{changing_hexagram['name']} ({changing_hexagram['symbol']})
变卦卦辞：{changing_hexagram['originalText']['guaCi']}
变卦彖传：{changing_hexagram['originalText']['tuanZhuan']}
变卦象传：{changing_hexagram['originalText']['xiangZhuan']}

【曾仕强解读变卦】
{changing_hexagram['interpretations']['zengShiqiang']['content']}
"""
        
        # 构建卦象解析部分
        hexagram_analysis = f"""<p><strong>本卦：</strong>{hexagram_info['name']} ({hexagram_info['symbol']})<br>
<strong>象征：</strong>[本卦的基本象征意义，结合卦辞和象传解释]</p>"""
        if has_changing:
            hexagram_analysis += f"""
<p><strong>变卦：</strong>{changing_hexagram['name']} ({changing_hexagram['symbol']})<br>
<strong>象征：</strong>[变卦的基本象征意义，结合卦辞和象传解释]</p>"""
        
        # 构建综合解读指导
        interpretation_guide = ""
        if has_changing:
            interpretation_guide = """[首先解读本卦：结合本卦卦辞、彖传、象传和曾仕强解读，详细阐述本卦对用户问题的启示，约 300-400 字]

[然后解读变卦：结合变卦卦辞、彖传、象传和曾仕强解读，详细阐述变卦对用户问题的启示，约 300-400 字]

[最后综合本卦和变卦：说明从本卦到变卦的变化趋势，两者之间的关系（如相辅相成、相反相成等），以及这种变化对用户所问之事的整体指引，约 200-300 字]"""
        else:
            interpretation_guide = "[结合本卦卦辞、彖传、象传和曾仕强解读，详细阐述对用户问题的启示，约 500-600 字]"
        
        # 构建总结指导
        summary_guide = ""
        if has_changing:
            summary_guide = "综合本卦和变卦的整体趋势，给用户一个明确的结论和展望"
        else:
            summary_guide = "基于本卦的智慧，给用户一个明确的结论和展望"
        
        # 构建篇幅说明
        length_note = ""
        if has_changing:
            length_note = "5. 如果有变卦，本卦和变卦的解读篇幅应该相当，各占约 40%，综合部分占约 20%"
        else:
            length_note = "5. 详细深入地解读本卦，给用户提供全面的指引"
        
        prompt = f"""你是一位精通易经的占卜大师，擅长结合传统智慧和现代生活给出人生建议。

【卦象信息】
本卦：{hexagram_info['name']} ({hexagram_info['symbol']})
卦辞：{hexagram_info['originalText']['guaCi']}
彖传：{hexagram_info['originalText']['tuanZhuan']}
象传：{hexagram_info['originalText']['xiangZhuan']}

【曾仕强解读】
{hexagram_info['interpretations']['zengShiqiang']['content']}

{changing_info}
【用户问题】
{question if question else '未提供具体问题'}

【问题类型】
{question_type}

请根据以上信息，为用户提供一个详细、实用、易于理解的卦象解释。

**返回格式要求（必须严格遵守）**：
使用 HTML 格式，结构如下：
<h4>📖 卦象解析</h4>
{hexagram_analysis}

<h4>🔮 综合解读</h4>
<p>{interpretation_guide}</p>

<h4>💡 行动建议</h4>
<ul>
<li>[建议 1 - 结合本卦和变卦的启示]</li>
<li>[建议 2 - 结合本卦和变卦的启示]</li>
<li>[建议 3 - 结合本卦和变卦的启示]</li>
<li>[建议 4 - 结合本卦和变卦的启示]</li>
<li>[建议 5 - 结合本卦和变卦的启示]</li>
</ul>

<h4>🌟 总结</h4>
<p>[总结性鼓励和指引，{summary_guide}]</p>

**注意事项**：
1. 卦象符号必须使用我提供的符号，不要自己生成或猜测
2. 使用 HTML 标签格式化内容，<strong>不要使用 Markdown 语法（如**加粗**）</strong>
3. 重点内容使用<strong>标签强调，不要用**符号
4. 语言亲切自然，避免过于学术化
{length_note}
6. 解读要具体、实用，能够真正帮助用户理解当前处境和做出决策
"""
    else:
        # 简化版本的提示词
        has_changing = changing_hexagram is not None
        keywords_str = '、'.join(hexagram_info.get('keywords', []))
        changing_keywords = '、'.join(changing_hexagram.get('keywords', [])) if has_changing else ''
        
        # 构建变卦信息部分
        changing_info = ""
        if has_changing:
            changing_info = f"""【变卦信息】
变卦：{changing_hexagram['name']} ({changing_hexagram.get('symbol', '')})
变卦关键词：{changing_keywords}
变卦解释：{changing_hexagram.get('interpretation', '')}
"""
        
        # 构建卦象解析部分
        hexagram_analysis = f"""<p><strong>本卦：</strong>{hexagram_info['name']} ({hexagram_info.get('symbol', '')})<br>
<strong>象征：</strong>[基于本卦关键词和解释，阐述本卦的基本象征意义]</p>"""
        if has_changing:
            hexagram_analysis += f"""
<p><strong>变卦：</strong>{changing_hexagram['name']} ({changing_hexagram.get('symbol', '')})<br>
<strong>象征：</strong>[基于变卦关键词和解释，阐述变卦的基本象征意义]</p>"""
        
        # 构建综合解读指导
        interpretation_guide = ""
        if has_changing:
            interpretation_guide = """[首先解读本卦：基于本卦的关键词和解释，结合用户问题，详细阐述本卦的启示，约 300-400 字]

[然后解读变卦：基于变卦的关键词和解释，结合用户问题，详细阐述变卦的启示，约 300-400 字]

[最后综合本卦和变卦：说明从本卦到变卦的变化趋势，以及这种变化对用户所问之事的整体指引，约 200-300 字]"""
        else:
            interpretation_guide = "[基于本卦的关键词和解释，结合用户问题，详细阐述启示，约 500-600 字]"
        
        # 构建总结指导
        summary_guide = ""
        if has_changing:
            summary_guide = "综合本卦和变卦的整体趋势，给用户一个明确的结论和展望"
        else:
            summary_guide = "基于本卦的智慧，给用户一个明确的结论和展望"
        
        # 构建篇幅说明
        length_note = ""
        if has_changing:
            length_note = "5. 如果有变卦，本卦和变卦的解读篇幅应该相当，各占约 40%，综合部分占约 20%"
        else:
            length_note = "5. 详细深入地解读本卦，给用户提供全面的指引"
        
        prompt = f"""你是一位精通易经的占卜大师。

【卦象信息】
本卦：{hexagram_info['name']} ({hexagram_info.get('symbol', '')})
关键词：{keywords_str}
本卦解释：{hexagram_info.get('interpretation', '')}

{changing_info}
【用户问题】
{question if question else '未提供具体问题'}

【问题类型】
{question_type}

请根据易经智慧，为用户提供一个详细、实用、易于理解的卦象解释。

**返回格式要求（必须严格遵守）**：
使用 HTML 格式，结构如下：
<h4>📖 卦象解析</h4>
{hexagram_analysis}

<h4>🔮 综合解读</h4>
<p>{interpretation_guide}</p>

<h4>💡 行动建议</h4>
<ul>
<li>[建议 1 - 结合本卦和变卦的启示]</li>
<li>[建议 2 - 结合本卦和变卦的启示]</li>
<li>[建议 3 - 结合本卦和变卦的启示]</li>
<li>[建议 4 - 结合本卦和变卦的启示]</li>
<li>[建议 5 - 结合本卦和变卦的启示]</li>
</ul>

<h4>🌟 总结</h4>
<p>[总结性鼓励和指引，{summary_guide}]</p>

**注意事项**：
1. 卦象符号必须使用我提供的符号，不要自己生成或猜测
2. 使用 HTML 标签格式化内容，<strong>不要使用 Markdown 语法（如**加粗**）</strong>
3. 重点内容使用<strong>标签强调，不要用**符号
4. 语言亲切自然，避免过于学术化
{length_note}
6. 解读要具体、实用，能够真正帮助用户理解当前处境和做出决策
"""
    
    try:
        # 调用通义千问
        print(f"[INFO] 正在调用 DashScope API...")
        response = dashscope.Generation.call(
            model='qwen-turbo',
            prompt=prompt,
            temperature=0.7,
            max_tokens=1500
        )
        
        if response.status_code == 200:
            print("[INFO] API 调用成功")
            return response.output.text
        else:
            print(f"[ERROR] API 调用失败：{response.code} - {response.message}")
            return generate_fallback_interpretation(hexagram_info, question, question_type, changing_hexagram)
    
    except Exception as e:
        print(f"[ERROR] 生成解释时出错：{e}")
        import traceback
        traceback.print_exc()
        return generate_fallback_interpretation(hexagram_info, question, question_type, changing_hexagram)

def generate_fallback_interpretation(
    hexagram_info: Dict,
    question: str,
    question_type: str,
    changing_hexagram: Optional[Dict] = None
) -> str:
    """当大模型不可用时，使用模板生成解释"""
    
    # 检查是否有完整的易经数据
    has_full_data = 'originalText' in hexagram_info
    
    if has_full_data:
        html = f"""
        <h4>📖 卦象原文</h4>
        <p><strong>卦名：</strong>{hexagram_info['name']} ({hexagram_info['symbol']})</p>
        <p><strong>卦辞：</strong>{hexagram_info['originalText']['guaCi']}</p>
        <p><strong>彖传：</strong>{hexagram_info['originalText']['tuanZhuan']}</p>
        <p><strong>象传：</strong>{hexagram_info['originalText']['xiangZhuan']}</p>
        
        <h4>🎓 曾仕强解读</h4>
        <p>{hexagram_info['interpretations']['zengShiqiang']['content']}</p>
        """
    else:
        # 简化版本
        keywords_str = '、'.join(hexagram_info.get('keywords', []))
        html = f"""
        <h4>� 卦象信息</h4>
        <p><strong>卦名：</strong>{hexagram_info['name']} ({hexagram_info['symbol']})</p>
        <p><strong>关键词：</strong>{keywords_str}</p>
        
        <h4>🎓 基本解读</h4>
        <p>{hexagram_info.get('interpretation', '此卦象需要结合具体情况进行分析。')}</p>
        """
    
    html += f"""
    <h4>�� 针对您的问题分析</h4>
    <p><strong>您所问：</strong>{question if question else '（未明确描述问题）'}</p>
    <p><strong>问题类型：</strong>{question_type}</p>
    """
    
    # 根据问题类型添加建议
    if has_full_data and 'fortune' in hexagram_info:
        type_mapping = {
            '事业': 'career',
            '财运': 'wealth',
            '感情': 'love',
            '健康': 'health',
            '学业': 'exam'
        }
        
        advice_key = type_mapping.get(question_type, 'general')
        if advice_key in hexagram_info['fortune']:
            html += f'<p><strong>建议：</strong>{hexagram_info["fortune"][advice_key]}</p>'
        else:
            html += f'<p><strong>总体运势：</strong>{hexagram_info["fortune"]["overall"]}</p>'
    else:
        # 简化版本的建议
        html += f'<p><strong>建议：</strong>根据{hexagram_info["name"]}的启示，'
        if question_type == '事业':
            html += '在事业上应审时度势，把握机会。'
        elif question_type == '财运':
            html += '在财运上宜保守稳健，不宜冒进。'
        elif question_type == '感情':
            html += '在感情上以诚相待，顺其自然。'
        elif question_type == '健康':
            html += '在健康上注意调养，保持良好作息。'
        elif question_type == '学业':
            html += '在学业上勤奋努力，必有收获。'
        else:
            html += '宜守正道，顺势而为。'
        html += '</p>'
    
    # 变卦信息
    if changing_hexagram:
        html += f"""
        <h4>🔄 变卦提示</h4>
        <p>本卦为"{hexagram_info['name']}"，变卦为"{changing_hexagram['name']}"。</p>
        <p>这表示您的情况可能会发生变化，需要灵活应对。</p>
        """
    
    return html

def detect_question_type(question: str) -> str:
    """检测问题类型"""
    if not question:
        return '综合'
    
    question_lower = question.lower()
    
    if re.search(r'事业 | 工作 | 职业 | 升职 | 跳槽 | 创业', question_lower):
        return '事业'
    elif re.search(r'财富 | 金钱 | 财运 | 投资 | 股票 | 生意 | 收入', question_lower):
        return '财运'
    elif re.search(r'感情 | 爱情 | 婚姻 | 姻缘 | 恋爱 | 分手 | 复合', question_lower):
        return '感情'
    elif re.search(r'健康 | 疾病 | 身体', question_lower):
        return '健康'
    elif re.search(r'考试 | 学业 | 学习 | 升学', question_lower):
        return '学业'
    else:
        return '综合'

@app.route('/api/interpret', methods=['POST'])
def interpret_hexagram():
    """
    解卦 API
    接收卦象信息和用户问题，返回 AI 生成的解释
    """
    try:
        print("[INFO] 收到解卦请求")
        data = request.json
        print(f"[INFO] 请求数据：{data}")
        
        hexagram_id = data.get('hexagramId')
        changing_hexagram_id = data.get('changingHexagramId')
        question = data.get('question', '')
        
        print(f"[INFO] 卦象 ID: {hexagram_id}, 变卦 ID: {changing_hexagram_id}, 问题：{question}")
        
        if not hexagram_id:
            print("[ERROR] 缺少卦象 ID")
            return jsonify({'error': '缺少卦象 ID'}), 400
        
        # 检索卦象信息
        hexagram_info = retrieve_hexagram_info(hexagram_id)
        print(f"[INFO] === 检索到的本卦信息 ===")
        print(f"[INFO] ID: {hexagram_info.get('id')}")
        print(f"[INFO] 卦名：{hexagram_info.get('name')}")
        print(f"[INFO] 符号：{hexagram_info.get('symbol')}")
        print(f"[INFO] 关键词：{hexagram_info.get('keywords')}")
        
        if not hexagram_info:
            print("[ERROR] 卦象不存在")
            return jsonify({'error': '卦象不存在'}), 404
        
        # 检索变卦信息
        changing_hexagram_info = None
        if changing_hexagram_id:
            changing_hexagram_info = retrieve_hexagram_info(changing_hexagram_id)
            print(f"[INFO] === 检索到的变卦信息 ===")
            print(f"[INFO] ID: {changing_hexagram_info.get('id')}")
            print(f"[INFO] 卦名：{changing_hexagram_info.get('name')}")
            print(f"[INFO] 符号：{changing_hexagram_info.get('symbol')}")
        
        # 检测问题类型
        question_type = detect_question_type(question)
        
        # 生成解释
        interpretation = generate_ai_interpretation(
            hexagram_info,
            question,
            question_type,
            changing_hexagram_info
        )
        
        return jsonify({
            'success': True,
            'hexagram': hexagram_info,
            'changingHexagram': changing_hexagram_info,
            'questionType': question_type,
            'interpretation': interpretation
        })
    
    except Exception as e:
        print(f"处理请求时出错：{e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/hexagram/<int:hexagram_id>', methods=['GET'])
def get_hexagram(hexagram_id: int):
    """获取单个卦象的详细信息"""
    hexagram_info = retrieve_hexagram_info(hexagram_id)
    if not hexagram_info:
        return jsonify({'error': '卦象不存在'}), 404
    
    return jsonify({
        'success': True,
        'hexagram': hexagram_info
    })

@app.route('/api/search', methods=['POST'])
def search_hexagrams():
    """根据关键词搜索相关卦象"""
    data = request.json
    keywords = data.get('keywords', [])
    
    if not keywords:
        return jsonify({'error': '缺少关键词'}), 400
    
    results = retrieve_similar_keywords(keywords)
    
    return jsonify({
        'success': True,
        'results': [r['hexagram'] for r in results]
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'dashscope_available': DASHSCOPE_AVAILABLE,
        'hexagrams_loaded': len(YIJING_DB['hexagrams'])
    })

if __name__ == '__main__':
    import sys
    # 设置标准输出编码为 utf-8，解决 Windows 终端 emoji 显示问题
    sys.stdout.reconfigure(encoding='utf-8')
    
    print("[INFO] 易经金钱卦后端服务启动中...")
    print(f"[INFO] 已加载 {len(YIJING_DB.get('hexagrams', []))} 个卦象")
    print(f"[INFO] DashScope 可用：{DASHSCOPE_AVAILABLE}")
    print("[INFO] 服务地址：http://localhost:5000")
    print("[INFO] ⚠️ 请在浏览器访问：http://localhost:5000  (不要直接打开 index.html)")
    print("[INFO] 按 Ctrl+C 停止服务")
    
    # 关闭 debug 模式和 reloader，避免服务自动重启
    app.run(debug=False, port=5000, host='0.0.0.0')
