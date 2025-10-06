"""
Example usage of the Copilot-Integrated AI Chatbot
"""

import asyncio
import json
from typing import List, Dict, Any

# Example of how to use the chatbot programmatically
class ChatbotExample:
    """Example usage of the chatbot system"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer demo-token"
        }
    
    async def example_queries(self):
        """Example queries demonstrating different use cases"""
        
        example_queries = [
            {
                "message": "What are the latest sales figures for Q4 2023?",
                "description": "Querying structured data from SQL Server"
            },
            {
                "message": "Find all documents related to the new product launch",
                "description": "Searching unstructured documents from SharePoint"
            },
            {
                "message": "What are the key findings from the market research report?",
                "description": "Extracting insights from local documents"
            },
            {
                "message": "Show me all contracts that expire in the next 3 months",
                "description": "Complex query across multiple data sources"
            },
            {
                "message": "What is our company's policy on remote work?",
                "description": "Policy document search"
            }
        ]
        
        print("🤖 Copilot-Integrated AI Chatbot Examples")
        print("=" * 50)
        
        for i, example in enumerate(example_queries, 1):
            print(f"\n📝 Example {i}: {example['description']}")
            print(f"Query: {example['message']}")
            print("-" * 30)
            
            # In a real implementation, you would make HTTP requests here
            # For this example, we'll simulate the response
            response = await self.simulate_chat_response(example['message'])
            self.display_response(response)
    
    async def simulate_chat_response(self, message: str) -> Dict[str, Any]:
        """Simulate a chat response (replace with actual API call)"""
        
        # Simulate different responses based on query type
        if "sales figures" in message.lower():
            return {
                "message": "Based on the Q4 2023 sales data, our revenue increased by 15% compared to Q3, reaching $2.3M. The top-performing products were Product A (35% of sales) and Product B (28% of sales).",
                "sources": [
                    {
                        "source_type": "sql_server",
                        "source_id": "sales_data:q4_2023",
                        "source_name": "Q4 2023 Sales Report",
                        "relevance_score": 0.95,
                        "excerpt": "Q4 2023 sales data showing 15% growth..."
                    }
                ],
                "confidence_score": 0.92,
                "processing_time": 1.8,
                "query_id": "query_1703123456_7890"
            }
        
        elif "product launch" in message.lower():
            return {
                "message": "I found several documents related to the new product launch, including the launch strategy document, marketing materials, and technical specifications. The launch is scheduled for March 2024 with a focus on the enterprise market.",
                "sources": [
                    {
                        "source_type": "sharepoint",
                        "source_id": "launch_strategy.docx",
                        "source_name": "Product Launch Strategy",
                        "relevance_score": 0.88,
                        "excerpt": "Launch strategy for new product targeting enterprise customers..."
                    },
                    {
                        "source_type": "sharepoint",
                        "source_id": "marketing_materials.pptx",
                        "source_name": "Marketing Materials",
                        "relevance_score": 0.82,
                        "excerpt": "Marketing presentation for product launch campaign..."
                    }
                ],
                "confidence_score": 0.85,
                "processing_time": 2.1,
                "query_id": "query_1703123457_7891"
            }
        
        elif "market research" in message.lower():
            return {
                "message": "The market research report reveals that our target market is growing at 12% annually, with increasing demand for AI-powered solutions. Key competitors are gaining market share, but we have a unique value proposition in our integration capabilities.",
                "sources": [
                    {
                        "source_type": "local_folder",
                        "source_id": "market_research_2024.pdf",
                        "source_name": "Market Research Report 2024",
                        "relevance_score": 0.91,
                        "excerpt": "Comprehensive market analysis showing 12% growth in target market..."
                    }
                ],
                "confidence_score": 0.89,
                "processing_time": 1.5,
                "query_id": "query_1703123458_7892"
            }
        
        elif "contracts" in message.lower():
            return {
                "message": "I found 5 contracts that expire in the next 3 months. The most critical ones are the Microsoft licensing agreement (expires Feb 15, 2024) and the office lease contract (expires Mar 30, 2024). I recommend starting renewal negotiations immediately.",
                "sources": [
                    {
                        "source_type": "sql_server",
                        "source_id": "contracts:ms_licensing",
                        "source_name": "Microsoft Licensing Agreement",
                        "relevance_score": 0.94,
                        "excerpt": "Microsoft Office 365 licensing agreement expiring Feb 15, 2024..."
                    },
                    {
                        "source_type": "sql_server",
                        "source_id": "contracts:office_lease",
                        "source_name": "Office Lease Contract",
                        "relevance_score": 0.91,
                        "excerpt": "Office space lease agreement expiring Mar 30, 2024..."
                    }
                ],
                "confidence_score": 0.93,
                "processing_time": 2.3,
                "query_id": "query_1703123459_7893"
            }
        
        else:
            return {
                "message": "I found the remote work policy document. According to the policy, employees can work remotely up to 3 days per week with manager approval. The policy includes guidelines for home office setup, communication expectations, and performance evaluation criteria.",
                "sources": [
                    {
                        "source_type": "sharepoint",
                        "source_id": "remote_work_policy.pdf",
                        "source_name": "Remote Work Policy 2024",
                        "relevance_score": 0.96,
                        "excerpt": "Company policy on remote work arrangements and guidelines..."
                    }
            }
    
    def display_response(self, response: Dict[str, Any]):
        """Display the chatbot response in a formatted way"""
        
        print(f"🤖 AI Response:")
        print(f"   {response['message']}")
        
        print(f"\n📊 Response Details:")
        print(f"   Confidence: {response['confidence_score']:.1%}")
        print(f"   Processing Time: {response['processing_time']:.1f}s")
        print(f"   Query ID: {response['query_id']}")
        
        if response['sources']:
            print(f"\n📚 Sources ({len(response['sources'])}):")
            for i, source in enumerate(response['sources'], 1):
                print(f"   {i}. {source['source_name']}")
                print(f"      Type: {source['source_type']}")
                print(f"      Relevance: {source['relevance_score']:.1%}")
                if source.get('excerpt'):
                    print(f"      Excerpt: {source['excerpt'][:100]}...")
                print()
    
    async def demonstrate_features(self):
        """Demonstrate key features of the chatbot"""
        
        print("\n🚀 Key Features Demonstration")
        print("=" * 50)
        
        features = [
            {
                "feature": "Multi-Source Search",
                "description": "Search across SharePoint, SQL Server, local folders, and DMS",
                "example": "Query: 'Show me all Q4 reports' → Searches all configured sources"
            },
            {
                "feature": "Source Traceability",
                "description": "Every response includes source references with relevance scores",
                "example": "Response includes document names, URLs, and relevance percentages"
            },
            {
                "feature": "Contextual Understanding",
                "description": "AI understands context and provides relevant answers",
                "example": "Query: 'What's our revenue?' → Understands 'revenue' means financial data"
            },
            {
                "feature": "Audit Logging",
                "description": "All queries and responses are logged for compliance",
                "example": "Query logs include user, timestamp, sources used, and processing time"
            },
            {
                "feature": "Performance Optimization",
                "description": "Sub-5 second response times with intelligent caching",
                "example": "Cached responses for common queries, parallel source searching"
            }
        ]
        
        for feature in features:
            print(f"\n✨ {feature['feature']}")
            print(f"   {feature['description']}")
            print(f"   Example: {feature['example']}")
    
    async def show_api_usage(self):
        """Show how to use the API programmatically"""
        
        print("\n🔧 API Usage Examples")
        print("=" * 50)
        
        # Example API calls
        api_examples = [
            {
                "endpoint": "POST /api/v1/chat",
                "description": "Send a chat query",
                "code": """
import httpx

async def send_chat_query(message: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/chat",
            json={
                "message": message,
                "user_id": "user123",
                "max_sources": 5
            },
            headers={"Authorization": "Bearer your-token"}
        )
        return response.json()
"""
            },
            {
                "endpoint": "GET /api/v1/health",
                "description": "Check system health",
                "code": """
import httpx

async def check_health():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/api/v1/health")
        return response.json()
"""
            },
            {
                "endpoint": "GET /api/v1/sources",
                "description": "Get available data sources",
                "code": """
import httpx

async def get_sources():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8000/api/v1/sources",
            headers={"Authorization": "Bearer your-token"}
        )
        return response.json()
"""
            }
        ]
        
        for example in api_examples:
            print(f"\n📡 {example['endpoint']}")
            print(f"   {example['description']}")
            print(f"   Code:")
            print(example['code'])


async def main():
    """Main example function"""
    
    chatbot = ChatbotExample()
    
    # Run examples
    await chatbot.example_queries()
    await chatbot.demonstrate_features()
    await chatbot.show_api_usage()
    
    print("\n🎉 Example completed!")
    print("\nTo run the actual chatbot:")
    print("1. Start the services: docker-compose up -d")
    print("2. Access the web interface: http://localhost")
    print("3. Or use the API directly with the examples above")


if __name__ == "__main__":
    asyncio.run(main())

