import React, { useState } from 'react';
import DocumentUpload from './components/DocumentUpload';
import QueryInterface from './components/QueryInterface';
import './App.css';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: Array<{
    source: string;
    score: number;
  }>;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);

  const handleUploadComplete = (result: any) => {
    console.log('Upload complete:', result);
    // Could add a notification system here
  };

  const handleQuery = async (query: string) => {
    if (!query.trim()) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: query,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsProcessing(true);

    try {
      // In production, this would call the actual API
      // const response = await queryRAG(query);
      
      // Mock response for POC
      await new Promise((resolve) => setTimeout(resolve, 1500));
      
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: `Based on the available documents, here's what I found about "${query}":\n\nRAG (Retrieval-Augmented Generation) is an AI architecture that combines information retrieval with text generation. It works by:\n\n1. Retrieving relevant documents from a knowledge base\n2. Using those documents as context for the language model\n3. Generating accurate, grounded responses\n\nThis approach significantly reduces hallucinations and provides traceable answers with source citations.`,
        timestamp: new Date(),
        sources: [
          { source: 'rag_overview.pdf', score: 0.92 },
          { source: 'vector_db_guide.pdf', score: 0.88 },
        ],
      };
      
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Query error:', error);
      // Add error message
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: 'I apologize, but I encountered an error processing your query. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Enterprise RAG Platform
          </h1>
          <p className="text-lg text-gray-600">
            Powered by AWS Bedrock & Vector Search
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Document Upload Section */}
          <div className="lg:col-span-1">
            <DocumentUpload onUploadComplete={handleUploadComplete} />
          </div>

          {/* Query Interface Section */}
          <div className="lg:col-span-2">
            <QueryInterface
              messages={messages}
              isProcessing={isProcessing}
              onQuery={handleQuery}
            />
          </div>
        </div>

        <footer className="mt-12 text-center text-gray-600 text-sm">
          <p>
            Built with React, TypeScript, and AWS Services
          </p>
          <p className="mt-1">
            © 2025 Manideep Reddy | <a href="https://github.com/Lebakmanideep" className="text-blue-600 hover:underline">GitHub</a>
          </p>
        </footer>
      </div>
    </div>
  );
}

export default App;

