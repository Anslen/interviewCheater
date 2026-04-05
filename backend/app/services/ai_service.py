"""AI service for LLM-based image analysis using Volces Ark Responses API."""

import json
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
            logger.warning("MODEL not configured in .env. Using default: doubao-seed-2-0-lite-260215")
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
            client = AsyncArk(
                base_url=self.api_base,
                api_key=self.api_key
            )

            # Use Responses API with direct list of messages
            # The SDK automatically calls Files API then Responses API
            response = await client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_image",
                                "image_url": f"file://{image_path}"
                            },
                            {
                                "type": "input_text",
                                "text": prompt_text
                            }
                        ]
                    }
                ]
            )

            # Extract content from response
            # Responses API returns content in the output list
            content = None
            
            # First try direct text attribute if available
            if hasattr(response, 'text') and response.text:
                content = response.text
            
            # Then check the output sequence (most common for Responses API)
            if not content and hasattr(response, 'output') and response.output:
                for item in response.output:
                    # Case 1: ResponseOutputMessage (contains a list of content items)
                    if hasattr(item, 'content') and isinstance(item.content, list):
                        for c in item.content:
                            # Search for ResponseOutputText that contains the actual text
                            if hasattr(c, 'text') and c.text:
                                content = c.text
                                break
                        if content: break
                    # Case 2: Direct text attribute on the item
                    elif hasattr(item, 'text') and item.text:
                        content = item.text
                        break
            
            if not content:
                # Last resort fallback: string representation search
                resp_str = str(response)
                logger.warning(f"Using string fallback for extraction. Response head: {resp_str[:200]}")
                # We already know where it is from logs, so this is just for extreme cases
                if "text='" in resp_str:
                    match = re.search(r"text='({.*})'", resp_str, re.DOTALL)
                    if match:
                        content = match.group(1).replace("\\\\n", "\\n").replace("\\\\\"", "\"")
            
            if not content:
                raise Exception(f"Failed to extract content from LLM response. Response ID: {response.id if hasattr(response, 'id') else 'unknown'}")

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
