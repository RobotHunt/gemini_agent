#!/usr/bin/env python3
"""
本地大模型浏览器代理 (Gemini Agent)
版本: 2.0 (Package Version)

功能：
1. 聊天 (文字/多轮对话)
2. 多图上传识别
3. GitHub 代码库导入分析
4. 工具调用 (Deep Research, Video, Image, Canvas, Education)
5. 模式切换 (快速/思考/Pro)
6. 对话管理 (列表/进入/重命名/删除)

使用前:
1. 运行 ./start_chrome.sh
2. 登录 gemini.google.com
3. 运行 python3 local_agent.py
"""

import sys
import os
import json
import ollama

# Ensure gemini_agent package is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gemini_agent import GeminiBrowser, chat, modes, tools, attachments, conversations

MODEL_NAME = "qwen2.5:3b"

# ============ Tool Definitions ============
TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': 'ask_gemini_text',
            'description': '纯文字提问，支持多轮对话。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'question': {'type': 'string', 'description': '问题内容'},
                    'filename': {'type': 'string', 'description': '保存文件名(.md)'}
                },
                'required': ['question', 'filename']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'ask_gemini_images',
            'description': '上传一张或多张图片并提问。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'image_paths': {
                        'type': 'array',
                        'items': {'type': 'string'},
                        'description': '图片绝对路径列表'
                    },
                    'question': {'type': 'string', 'description': '关于图片的问题'},
                    'filename': {'type': 'string', 'description': '保存文件名(.md)'}
                },
                'required': ['image_paths', 'question', 'filename']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'import_github_repos',
            'description': '导入一个或多个 GitHub 仓库代码并进行分析。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'repo_urls': {
                        'type': 'array',
                        'items': {'type': 'string'},
                        'description': 'GitHub 仓库 URL 列表'
                    },
                    'question': {'type': 'string', 'description': '分析需求'},
                    'filename': {'type': 'string', 'description': '保存文件名(.md)'}
                },
                'required': ['repo_urls', 'question', 'filename']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'switch_mode',
            'description': '切换 Gemini 模式 (快速/思考/Pro)。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'mode': {'type': 'string', 'enum': ['快速', '思考', 'Pro']}
                },
                'required': ['mode']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'use_tool',
            'description': '选择并使用 Gemini 内置工具。注意：必须在「快速」模式下使用。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'tool_name': {
                        'type': 'string',
                        'enum': ['Deep Research', '制作视频', '生成图片', 'Canvas', '学习辅导']
                    }
                },
                'required': ['tool_name']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'manage_conversation',
            'description': '管理对话列表 (列出/进入/重命名/删除)。',
            'parameters': {
                'type': 'object',
                'properties': {
                    'action': {'type': 'string', 'enum': ['list', 'enter', 'rename', 'delete']},
                    'title': {'type': 'string', 'description': '目标对话标题 (enter/rename/delete 时必填)'},
                    'new_title': {'type': 'string', 'description': '新标题 (rename 时必填)'}
                },
                'required': ['action']
            }
        }
    }
]

SYSTEM_PROMPT = """你是一个运行在本地的 AI 助手，通过操作浏览器与 Gemini 交互。

能力列表：
1. ask_gemini_text: 文字提问
2. ask_gemini_images: 多图上传提问
3. import_github_repos: 导入 GitHub 仓库分析
4. switch_mode: 切换 快速/思考/Pro 模式
5. use_tool: 使用 Deep Research 等工具 (需先切到快速模式)
6. manage_conversation: 对话管理 (list/enter/rename/delete)

请根据用户需求自动选择工具。如果用户没有指定文件名，请自动生成 .md 文件名。
"""

def main():
    print("=" * 50)
    print("  🤖 Gemini Agent 2.0 (Package Version) 已启动")
    print(f"  📦 本地模型: {MODEL_NAME}")
    print("=" * 50)

    try:
        gb = GeminiBrowser()
        gb.connect()
        page = gb.page or gb.open_gemini()
        print("✅ 已连接 Chrome + Gemini\n")
    except Exception as e:
        print(f"❌ 连接失败: {e}\n请确保运行了 ./start_chrome.sh 并登录了 Gemini")
        return

    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 再见！")
            break

        if not user_input:
            continue
        if user_input.lower() in ('exit', 'quit', 'q'):
            print("👋 再见！")
            break

        # Check for simple conversation commands first
        if user_input == "/list":
            convos = conversations.list_conversations(page)
            for c in convos:
                print(f"• {c['title']}")
            continue

        messages.append({'role': 'user', 'content': user_input})
        print("\n🧠 思考中...")

        try:
            response = ollama.chat(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
            )
        except Exception as e:
            print(f"❌ Ollama 调用失败: {e}")
            continue

        msg = response.get('message', {})
        if msg.get('tool_calls'):
            messages.append(msg)
            for tc in msg['tool_calls']:
                fname = tc['function']['name']
                args = tc['function']['arguments']
                print(f"\n🔧 调用工具: {fname}")
                print(f"   参数: {json.dumps(args, ensure_ascii=False)}")

                result = "执行成功"
                try:
                    if fname == 'ask_gemini_text':
                        ans = chat.send_message(page, args['question'])
                        path = chat.save_response(ans, args['filename'], args['question'])
                        result = f"回复已保存: {path}\n内容预览: {ans[:100]}..."
                        print(f"  ✅ {result}")

                    elif fname == 'ask_gemini_images':
                        attachments.upload_files(page, args['image_paths'])
                        ans = chat.send_message(page, args['question'])
                        path = chat.save_response(ans, args['filename'], args['question'])
                        result = f"图片回复已保存: {path}"
                        print(f"  ✅ {result}")

                    elif fname == 'import_github_repos':
                        attachments.import_github_repos(page, args['repo_urls'])
                        ans = chat.send_message(page, args['question'])
                        path = chat.save_response(ans, args['filename'], args['question'])
                        result = f"代码分析已保存: {path}"
                        print(f"  ✅ {result}")

                    elif fname == 'switch_mode':
                        new_mode = modes.set_mode(page, args['mode'])
                        result = f"已切换到模式: {new_mode}"
                        print(f"  ✅ {result}")

                    elif fname == 'use_tool':
                        # Ensure Quick mode first
                        try:
                            modes.set_mode(page, "快速")
                        except: pass
                        tools.select_tool(page, args['tool_name'])
                        result = f"已选择工具: {args['tool_name']}"
                        print(f"  ✅ {result}")

                    elif fname == 'manage_conversation':
                        action = args['action']
                        if action == 'list':
                            items = conversations.list_conversations(page)
                            result = "对话列表:\n" + "\n".join([f"• {c['title']}" for c in items])
                        elif action == 'enter':
                            conversations.enter_conversation(page, args['title'])
                            result = f"已进入对话: {args['title']}"
                        elif action == 'rename':
                            conversations.rename_conversation(page, args['title'], args['new_title'])
                            result = f"已重命名: {args['title']} -> {args['new_title']}"
                        elif action == 'delete':
                            conversations.delete_conversation(page, args['title'])
                            result = f"已删除对话: {args['title']}"
                        print(f"  ✅ {result}")

                except Exception as e:
                    result = f"❌ 执行出错: {str(e)}"
                    print(f"  {result}")

                messages.append({'role': 'tool', 'content': str(result)})

            # Final response
            try:
                final = ollama.chat(model=MODEL_NAME, messages=messages)
                content = final['message']['content']
                if content:
                    print(f"\n🤖 助手: {content}")
                messages.append(final['message'])
            except: pass
        else:
            content = msg.get('content', '')
            print(f"\n🤖 助手: {content}")
            messages.append(msg)

if __name__ == "__main__":
    main()
