# 论文讨论功能 (Paper Discussion Feature)

## 功能概述

现在你可以与AI持续讨论一篇论文，而不需要每次都重新输入paper ID。

## 使用方法

### 1. 开始讨论
```
/discuss <paper_id>
```
或者带问题开始：
```
/discuss <paper_id> 这篇论文的主要贡献是什么？
```

### 2. 持续对话
开始讨论后，直接发送消息即可继续讨论同一篇论文：
```
这个方法有什么局限性？
能详细解释一下实验设置吗？
与之前的工作相比有什么优势？
```

### 3. 结束讨论
```
/end_discuss
```

## 功能特点

- **上下文保持**：AI会记住你们之前的对话（最近10条消息）
- **对话历史**：所有对话都保存在数据库中
- **状态管理**：系统会跟踪你当前正在讨论的论文
- **清晰提示**：在讨论模式下，bot会提示你可以继续提问

## 示例对话流程

```
用户: /discuss 123
Bot: 📄 [论文标题]
     [AI分析...]
     🔗 Read full paper: [链接]
     💡 You can continue asking questions about this paper. Just send your message.
     Use /end_discuss to stop discussing.

用户: 这篇论文使用了什么数据集？
Bot: [AI回答...]
     💡 Continue asking or use /end_discuss to stop.

用户: 实验结果如何？
Bot: [AI回答...]
     💡 Continue asking or use /end_discuss to stop.

用户: /end_discuss
Bot: ✅ Ended discussion about: [论文标题]
     You can start a new discussion anytime with /discuss <paper_id>
```

## 技术实现

### 数据库变更
1. **新表 `discussions`**：保存对话历史
   - user_id: 用户ID
   - paper_id: 论文ID
   - role: 'user' 或 'assistant'
   - content: 消息内容
   - created_at: 时间戳

2. **users表新字段**：
   - current_discussing_paper_id: 当前讨论的论文ID

### 新增命令
- `/discuss <paper_id>` - 开始讨论
- `/end_discuss` - 结束讨论

### 消息处理
- 普通文本消息会被识别为对当前论文的继续讨论
- 如果没有在讨论模式，会提示使用 `/help`

## 注意事项

1. 一次只能讨论一篇论文
2. 对话历史保留最近10条消息作为上下文
3. 如果论文被删除，讨论会自动结束
4. 所有对话都会被记录用于改进服务
