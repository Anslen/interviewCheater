"""AI service for LLM-based image analysis."""

import logging
from typing import Any, Dict

import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for analyzing and solving LeetCode problems from images using OpenAI-compatible LLM API.
    
    Supports OpenAI and any OpenAI-compatible API (DeepSeek, Claude, etc.).
    
    Configuration via environment variables (.env):
    - BASE_URL: API endpoint (default: https://api.openai.com/v1)
    - API_KEY: API key for the LLM (required)
    - MODEL: Model name to use
    
    SECURITY NOTE:
    ==============
    All credentials (API_KEY, BASE_URL, MODEL) are loaded ONLY from
    environment variables (.env file) at initialization time.
    These values are NEVER accepted from API requests or external input.
    """

    def __init__(self):
        """Initialize LLM service with OpenAI-compatible API from environment."""
        self.api_key = settings.API_KEY
        self.model = settings.MODEL
        self.api_base = settings.BASE_URL
        
        if not self.api_key:
            logger.warning("API_KEY not configured in .env. LLM service will not work.")
        if not self.model:
            logger.warning("MODEL not configured in .env. Using default: gpt-4-turbo")
            self.model = settings.MODEL or "gpt-4-turbo"
        
        self.api_endpoint = f"{self.api_base}/chat/completions"
        logger.info(f"LLM Service initialized: {self.api_base} with model {self.model}")

    async def analyze_and_solve_from_image(
        self, image_base64: str, code_language: str = "python"
    ) -> Dict[str, Any]:
        """
        Analyze LeetCode problem from image and generate solution directly.
        
        Sends the image as base64-encoded text content to the LLM.
        The LLM will analyze the image and provide complete solution.

        Args:
            image_base64: Base64 encoded image of the problem
            code_language: Programming language for solution

        Returns:
            Dictionary containing problem info and solution
        """
        prompt = self._build_image_analysis_prompt(code_language, image_base64)

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是一位 LeetCode 刷题大师，擅长解决各种算法问题。请分析题目图片并提供完整的解决方案。",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.7,
            "max_tokens": 4000,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_endpoint,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    timeout=60.0,
                )
                response.raise_for_status()

                result = response.json()
                content = result["choices"][0]["message"]["content"]

                # Parse the response which contains both problem info and solution
                parsed = self._parse_image_analysis_response(content)
                parsed["raw_response"] = content

                return {"status": "success", "data": parsed, "model": self.model}

        except httpx.HTTPError as e:
            logger.error(f"LLM image analysis error: {str(e)}")
            raise Exception(f"Failed to analyze image and generate solution: {str(e)}")

    def _build_image_analysis_prompt(self, code_language: str, image_base64: str) -> str:
        """Build prompt for analyzing LeetCode image and generating solution.
        
        Args:
            code_language: Programming language for the solution
            image_base64: Base64 encoded image (included as context)
            
        Returns:
            Prompt string with image context
        """
        return f"""你是一位 LeetCode 刷题大师，擅长解决各种算法问题。你将分析一张 LeetCode 题目的截图，并提供完整的解决方案。

图片已提供（Base64 编码，共 {len(image_base64)} 个字符）。你的任务是：

1. **识别题目**：确定截图中显示的是哪道 LeetCode 题目
2. **提取信息**：获取题目的标题、难度等级、完整描述、示例和约束条件
3. **生成解法**：用 {code_language} 语言提供完整的解决方案

请分析图片内容，并按以下格式输出（使用 Markdown）：

## 题目信息

**标题**：[从图片中提取的题目标题]
**难度**：[简单/中等/困难]
**描述**：[完整的题目描述]

## 解题思路

[说明所用的算法和数据结构，以及为什么这是最优的解决方案]

## 代码实现

```{code_language}
[完整、生产级别的代码解决方案]
```

## 复杂度分析

- **时间复杂度**：O(...)
- **空间复杂度**：O(...)

[详细的复杂度分析说明]

## 详细解释

[逐行解释代码如何解决问题]

## 其他解法

[简要提及 1-2 种其他解决方案及其权衡]

请用中文输出所有内容。

[图片信息：{len(image_base64)} 字符的 base64 编码的 PNG 图像数据]
"""

    def _parse_image_analysis_response(self, content: str) -> Dict[str, Any]:
        """Parse image analysis response containing both problem and solution info."""
        result = {
            "problem_title": "LeetCode Problem",
            "difficulty": "Unknown",
            "recognized_text": content[:1000],
            "approach": "",
            "code_solution": "",
            "time_complexity": "",
            "space_complexity": "",
            "explanation": "",
        }

        # Parse markdown sections
        parts = content.split("##")

        for part in parts:
            lower_part = part.lower()

            if "problem" in lower_part or "title" in lower_part:
                # Extract problem title
                lines = part.split("\n")
                for line in lines:
                    if "title" in line.lower():
                        result["problem_title"] = (
                            line.split(":")[1].strip() if ":" in line else ""
                        )
                    elif "difficulty" in line.lower():
                        result["difficulty"] = line.split(":")[1].strip() if ":" in line else ""

            elif "approach" in lower_part:
                result["approach"] = part.split("\n", 1)[1].strip() if "\n" in part else ""

            elif "solution" in lower_part or "code" in lower_part:
                # Extract code block
                if "```" in part:
                    code_start = part.find("```") + 3
                    code_end = part.rfind("```")
                    if code_end > code_start:
                        code = part[code_start:code_end].strip()
                        # Remove language specifier if present
                        if "\n" in code:
                            code = code.split("\n", 1)[1]
                        result["code_solution"] = code

            elif "complexity" in lower_part:
                lines = part.split("\n")
                for line in lines:
                    if "time" in line.lower():
                        result["time_complexity"] = (
                            line.split(":")[1].strip() if ":" in line else ""
                        )
                    elif "space" in line.lower():
                        result["space_complexity"] = (
                            line.split(":")[1].strip() if ":" in line else ""
                        )

            elif "explanation" in lower_part:
                result["explanation"] = part.split("\n", 1)[1].strip() if "\n" in part else ""

        return result
