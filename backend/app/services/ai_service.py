# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""AI service for LLM-based image analysis using Volces Ark Responses API."""

import json
import asyncio
import logging
import os
import re
from typing import Any, Dict

from volcenginesdkarkruntime import AsyncArk

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for analyzing and solving LeetCode problems from images using Volces Ark API.

    Uses the Responses API with file path support for direct local file upload.
    The SDK automatically handles file upload via Files API.

    Configuration via environment variables (.env):
    - BASE_URL: Ark API endpoint (default: https://ark.cn-beijing.volces.com/api/v3)
    - API_KEY: API key for authentication (required)
    - MODEL: Model name to use (e.g., doubao-seed-2-0-lite-260215)

    SECURITY NOTE:
    ==============
    All credentials (API_KEY, BASE_URL, MODEL) are loaded ONLY from
    environment variables (.env file) at initialization time.
    These values are NEVER accepted from API requests or external input.
    """

    def __init__(self):
        """Initialize LLM service with Volces Ark API."""
        self.api_key = settings.API_KEY
        self.model = settings.MODEL
        self.api_base = settings.BASE_URL

        if not self.api_key:
            logger.warning("API_KEY not configured in .env. LLM service will not work.")
        if not self.model:
            logger.warning(
                "MODEL not configured in .env. Using default: doubao-seed-2-0-lite-260215"
            )
            self.model = settings.MODEL or "doubao-seed-2-0-lite-260215"

        logger.info(f"LLM Service initialized: {self.api_base} with model {self.model}")

    async def analyze_and_solve_from_image(
        self, image_path: str, code_language: str = "python"
    ) -> Dict[str, Any]:
        """
        Analyze LeetCode problem from image and generate solution.

        Uses Volces Ark Responses API with file path upload.
        The SDK automatically handles file upload via Files API.

        Args:
            image_path: Local file path to the problem image
            code_language: Programming language for solution (default: python)

        Returns:
            Dictionary containing problem info and solution

        Raises:
            FileNotFoundError: If image file does not exist
            Exception: If LLM API call fails
        """
        try:
            # Verify file exists
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found: {image_path}")

            # Build prompt for image analysis
            prompt_text = self._build_image_analysis_prompt(code_language)

            # Initialize async client
            client = AsyncArk(base_url=self.api_base, api_key=self.api_key)

            # Use Responses API with direct list of messages
            # The SDK automatically calls Files API then Responses API
            response = await client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_image", "image_url": f"file://{image_path}"},
                            {"type": "input_text", "text": prompt_text},
                        ],
                    }
                ],
            )

            # Extract content from response
            # Responses API returns content in the output list
            content = None

            # First try direct text attribute if available
            if hasattr(response, "text") and response.text:
                content = response.text

            # Then check the output sequence (most common for Responses API)
            if not content and hasattr(response, "output") and response.output:
                for item in response.output:
                    # Case 1: ResponseOutputMessage (contains a list of content items)
                    if hasattr(item, "content") and isinstance(item.content, list):
                        for c in item.content:
                            # Search for ResponseOutputText that contains the actual text
                            if hasattr(c, "text") and c.text:
                                content = c.text
                                break
                        if content:
                            break
                    # Case 2: Direct text attribute on the item
                    elif hasattr(item, "text") and item.text:
                        content = item.text
                        break

            if not content:
                # Last resort fallback: string representation search
                resp_str = str(response)
                logger.warning(
                    f"Using string fallback for extraction. Response head: {resp_str[:200]}"
                )
                # We already know where it is from logs, so this is just for extreme cases
                if "text='" in resp_str:
                    match = re.search(r"text='({.*})'", resp_str, re.DOTALL)
                    if match:
                        content = match.group(1).replace("\\\\n", "\\n").replace('\\\\"', '"')

            if not content:
                raise Exception(
                    f"Failed to extract content from LLM response. Response ID: {response.id if hasattr(response, 'id') else 'unknown'}"
                )

            # Parse the response which contains problem and solution info
            parsed = self._parse_image_analysis_response(content)
            parsed["raw_response"] = content

            return {"status": "success", "data": parsed, "model": self.model}

        except FileNotFoundError as e:
            logger.error(f"Image file error: {str(e)}")
            raise Exception(f"Image file not found: {str(e)}")
        except Exception as e:
            logger.error(f"LLM image analysis error: {str(e)}")
            raise Exception(f"Failed to analyze image and generate solution: {str(e)}")

    def _build_image_analysis_prompt(self, code_language: str) -> str:
        """Build prompt for analyzing LeetCode image and generating solution.

        Args:
            code_language: Programming language for the solution

        Returns:
            Prompt string for LLM
        """
        return f"""
你是一位资深的LeetCode解题专家，擅长从题目截图中提取关键信息并提供高效的解题方案。你的任务是根据提供的LeetCode题目截图和指定的编程语言，完成以下操作：

## 输入:
- LeetCode题目截图
- 目标编程语言: {code_language}

## 任务要求:
1.  **题号识别**:
    *   仔细分析截图内容，准确识别并提取题目编号（如：1、100、206等）。
2.  **解题思路**:
    *   理解题目要求，分析问题类型（如数组、链表、动态规划等）。
    *   提供清晰、简洁的解题思路，包括算法选择、时间复杂度分析等。
    *   分点列出清晰的思路
3.  **代码实现**:
    *   根据解题思路，编写正确可运行的{code_language}代码，按照LeetCode要求的格式，将解答放在Solution类的对应方法下。
    *   代码需包含必要的注释，确保可读性。
    *   符合格式规范。

## 输出格式:
请按照以下JSON格式输出结果，确保所有字段完整且格式正确。
{{
    "number": "1",
    "approach": "这是一道两数之和的问题，可以通过哈希表实现O(n)的时间复杂度。遍历数组时，将每个元素的目标差值存入哈希表，当遇到匹配的差值时返回结果。",
    "code": "class Solution:\\n    def twoSum(self, nums: List[int], target: int) - List[int]:\\n        hash_map = {{}}\\n        for i, num in enumerate(nums):\\n            complement = target - num\\n            if complement in hash_map:\\n                return [hash_map[complement], i]\\n            hash_map[num] = i\\n        return []"
}}
"""

    def _parse_image_analysis_response(self, content: str) -> Dict[str, Any]:
        """Parse image analysis response containing problem and solution info.

        Extracts structured information from JSON-formatted LLM response.

        Args:
            content: LLM response text in JSON format (possibly wrapped in markdown)

        Returns:
            Dictionary with parsed fields: problem_title, difficulty, approach,
            code_solution, time_complexity, space_complexity, explanation
        """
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

        try:
            # Try to find JSON block in the response
            json_str = content
            if "```json" in content:
                match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
                if match:
                    json_str = match.group(1)
            elif "```" in content:
                match = re.search(r"```\s*(.*?)\s*```", content, re.DOTALL)
                if match:
                    json_str = match.group(1)

            # Clean up potential extra text before/after JSON if not in code blocks
            if not json_str.strip().startswith("{"):
                match = re.search(r"(\{.*\})", json_str, re.DOTALL)
                if match:
                    json_str = match.group(1)

            data = json.loads(json_str)

            # Map JSON fields to result dictionary
            if "number" in data:
                result["problem_title"] = f"Problem {data['number']}"

            if "approach" in data:
                result["approach"] = data["approach"]
                # Try to extract complexity from approach if mentioned
                if "时间复杂度" in data["approach"] or "O(" in data["approach"]:
                    # Basic extraction logic for complexity if needed
                    pass

            if "code" in data:
                result["code_solution"] = data["code"]

            # Set recognized text to the full content for debugging
            result["recognized_text"] = content

        except Exception as e:
            logger.error(f"Failed to parse LLM JSON response: {str(e)}")
            # Fallback to simple markdown parsing if JSON fails
            result["explanation"] = f"JSON解析失败，原始输出: {content[:500]}..."

        return result

    async def extract_interviewer_questions(self, transcript: str) -> list[str]:
        """Extract interview questions from a speech transcript."""

        prompt = (
            "You are an expert technical interviewer assistant.\n"
            "Analyze the following speech-to-text transcript from an interviewer.\n"
            "Identify ALL distinct technical or behavioral questions asked by the interviewer.\n"
            "If no questions are asked (e.g. greetings, statements, or incomplete sentences), "
            "return an empty JSON array.\n"
            "IMPORTANT: Your response MUST be a pure JSON array of strings.\n\n"
            f"Transcript: {transcript}\n\n"
            "JSON Array:"
        )

        try:
            client = AsyncArk(
                api_key=self.api_key,
                base_url=self.api_base,
            )

            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You output only JSON arrays. No extra text."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
            )

            content = response.choices[0].message.content.strip()
            # Clean up potential markdown formatting code blocks
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]

            content = content.strip()

            questions = json.loads(content)
            if isinstance(questions, list):
                return questions
            return []
        except Exception as e:
            logger.error(f"Error extracting questions: {e}")
            return []

    async def answer_single_question(self, question: str) -> str:
        """Provide an answer to a single interview question."""
        prompt = f"""
你现在需要扮演一家科技公司程序岗位的面试者，任务是判断输入的句子是否是面试官提出的技术问题。
以下是输入的句子：
<sentence>
{question}
</sentence>
请严格按照以下规则进行判断和操作：
判断标准：
1. 首先检查句子是否包含疑问词（如“什么”“怎么”“为什么”“哪里”“何时”“谁”等）、疑问语气或问号。
2. 仅将与程序岗位面试相关的技术问题视为有效问题，例如“归并排序如何实现”；与面试无关的问题（如“你什么时候毕业？”）或非技术问题不属于有效范围。
输出规则：
- 若输入句子是符合要求的技术问题：请给出简洁、直接、抓住重点的回答，避免多余信息。
- 若输入句子不是问题，或属于与面试无关的问题：不输出任何内容。
请严格遵守上述所有要求执行任务。"""

        try:
            client = AsyncArk(
                api_key=self.api_key,
                base_url=self.api_base,
            )

            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt},
                ],
                temperature=0.5,
            )

            answer = response.choices[0].message.content.strip()
            # If the response is empty or matches "空" or "(空)", treat it as no answer
            if not answer or answer in ["空", "(空)", "（空）"]:
                return ""
            return answer
        except Exception as e:
            logger.error(f"Error answering question '{question}': {e}")
            return "Failed to generate answer."

    async def process_interviewer_transcript(self, transcript: str) -> list[Dict[str, str]]:
        """
        Process the transcript from the interviewer, extract questions,
        and concurrently answer all of them to support multiple questions.
        """
        questions = await self.extract_interviewer_questions(transcript)

        if not questions:
            return []

        # Concurrently generate answers for all detected questions (Multi-threading / Async execution)
        tasks = [self.answer_single_question(q) for q in questions]
        answers = await asyncio.gather(*tasks)

        # Filter out empty answers
        results = [
            {"question": q, "answer": ans} 
            for q, ans in zip(questions, answers) 
            if ans.strip()
        ]

        return results
