# 易经金钱卦系统 - 完整实现方案

## 📁 文件结构

```
金钱卦/
├── index.html          # 前端页面
├── server.py           # Flask 后端服务
├── yiJingDB.json       # 易经数据库
├── requirements.txt    # Python 依赖
└── README.md          # 使用说明
```

## 🎯 实现方案

### 1. RAG 架构

```
用户起卦 → 检索易经数据库 → 构建 Prompt → 调用大模型 → 生成个性化解释
```

### 2. 数据流

```javascript
// 前端
1. 用户掷硬币得卦象 (hexagram_id)
2. 获取用户问题 (question)
3. POST /api/interpret { hexagramId, question }
4. 显示 AI 生成的解释

// 后端
1. 接收请求
2. 从 yiJingDB.json 检索卦象信息 (RAG 检索)
3. 构建 Prompt 包含：
   - 卦辞、彖传、象传原文
   - 曾仕强解读
   - 用户问题和类型
4. 调用 DashScope API (通义千问)
5. 返回生成的解释
```

### 3. Prompt 模板

```python
prompt = f"""
你是一位精通易经的占卜大师，擅长结合传统智慧和现代生活给出人生建议。

【卦象信息】
本卦：{hexagram_name}
卦辞：{gua_ci}
彖传：{tuan_zhuan}
象传：{xiang_zhuan}

【曾仕强解读】
{zeng_interpretation}

【用户问题】
{user_question}

【问题类型】
{question_type}

【变卦】(如有)
{changing_hexagram_info}

请根据以上信息，为用户提供一个详细、实用、易于理解的卦象解释。

要求：
1. 先解释卦象的基本含义
2. 结合用户的具体问题类型给出建议
3. 引用易经原文并做现代解读
4. 如果有变卦，说明变化趋势
5. 给出具体可行的行动建议
6. 语言亲切自然，避免过于学术化
"""
```

## 📝 使用步骤

### 快速体验（无需 API）

1. 直接打开 `index.html`
2. 输入问题，掷硬币起卦
3. 查看本地简化的卦辞解释

### 完整体验（需要 API）

1. 安装依赖：`pip install -r requirements.txt`
2. 配置 API Key：`setx DASHSCOPE_API_KEY "your_key"`
3. 启动后端：`python server.py`
4. 打开前端：`index.html`
5. 享受 AI 生成的详细解释！

## 🎨 前端展示结构

```html
<div class="result-area">
    <!-- 卦象基本信息 -->
    <div class="hexagram-display">
        <h2>乾为天 ䷀</h2>
    </div>
    
    <!-- 六爻显示 -->
    <div class="lines-display">...</div>
    
    <!-- 本卦 -->
    <div class="original-hexagram">
        <h3>本卦</h3>
        <div class="hexagram-symbol">䷀</div>
    </div>
    
    <!-- 变卦（如有） -->
    <div class="changing-hexagram">
        <h3>变卦</h3>
        <div class="hexagram-symbol">䷁</div>
    </div>
    
    <!-- 解卦内容 -->
    <div class="interpretation">
        <h3>📜 解卦</h3>
        
        <!-- 卦象原文 -->
        <div class="original-text">
            <h4>📖 卦象原文</h4>
            <p><strong>卦辞：</strong>元亨利贞。</p>
            <p><strong>彖传：</strong>大哉乾元...</p>
            <p><strong>象传：</strong>天行健，君子以自强不息。</p>
        </div>
        
        <!-- 易学大家解读 -->
        <div class="master-interpretation">
            <h4>🎓 曾仕强解读</h4>
            <p>乾卦是纯阳之卦...</p>
        </div>
        
        <!-- 针对用户的分析 -->
        <div class="personalized-analysis">
            <h4>🎯 针对您的问题分析</h4>
            <p>您所问：我的事业运如何？</p>
            <p>建议：在事业上，此卦显示...</p>
        </div>
    </div>
</div>
```

## 🔑 关键代码

### 前端 API 调用

```javascript
async function fetchInterpretation(hexagramId, changingHexagramId, question) {
    try {
        const response = await fetch(`${API_BASE_URL}/interpret`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                hexagramId,
                changingHexagramId: changingHexagramId || null,
                question
            })
        });
        
        const data = await response.json();
        return data.interpretation;
    } catch (error) {
        console.error('获取解释失败:', error);
        return generateFallbackInterpretation(hexagramId, question);
    }
}
```

### 后端 RAG 检索

```python
def retrieve_hexagram_info(hexagram_id):
    """从数据库检索卦象信息"""
    for hexagram in YIJING_DB['hexagrams']:
        if hexagram['id'] == hexagram_id:
            return hexagram
    return None

def retrieve_similar_keywords(keywords, top_k=3):
    """根据关键词检索相关卦象"""
    results = []
    for hexagram in YIJING_DB['hexagrams']:
        match_count = sum(1 for kw in keywords if kw in hexagram['keywords'])
        if match_count > 0:
            results.append({'hexagram': hexagram, 'score': match_count})
    
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]
```

## 🌟 特色功能

1. **个性化解释**：根据用户问题类型（事业/财运/感情/健康/学业）生成针对性建议
2. **变卦分析**：自动识别变爻，解释变化趋势
3. **分层展示**：卦象原文 → 大家解读 → 个人分析
4. **Fallback 机制**：API 不可用时使用本地解释

## 📊 示例输出

**用户问题**：我想跳槽，时机合适吗？

**AI 生成解释**：

```
📖 卦象原文
卦名：乾为天 (䷀)
卦辞：元亨利贞。
彖传：大哉乾元，万物资始...
象传：天行健，君子以自强不息。

🎓 曾仕强解读
乾卦是纯阳之卦，象征天道运行刚健有力...

🎯 针对您的事业问题分析
您所问：我想跳槽，时机合适吗？

此卦显示您在事业上正处于"飞龙在天"的阶段，有很强的能力和机遇。

建议：
1. ✅ 适合主动出击，拓展新的机会
2. ⚠️ 但不可独断专行，要听取他人意见
3. 💡 如果有变卦，说明情况可能变化，需谨慎决策

变卦提示：本卦为"乾为天"，变卦为"坤为地"，表示从刚健转为柔顺，建议在新环境中保持谦虚学习的态度。
```

## 🚀 下一步

1. 完善 yiJingDB.json 中 64 卦的完整数据
2. 优化 Prompt 提升生成质量
3. 添加更多易学大家的解读
4. 实现多轮对话，深入解答用户疑问
