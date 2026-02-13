"use client";

import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import React, { useState } from 'react';
import { Send } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

export function ChatArea() {
    const [messages, setMessages] = useState<ChatMessage[]>([
        { role: 'assistant', content: 'Bonjour. Je suis l\'assistant IA de Garcia Ingénierie. Comment puis-je vous aider aujourd\'hui ?' }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMessage: ChatMessage = { role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        // Real API call to Flask backend
        try {
            const response = await fetch('http://localhost:5001/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query: input }),
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();

            setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.response || "Désolé, je n'ai pas reçu de réponse valide."
            }]);
        } catch (error) {
            console.error('Error:', error);
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: "Erreur de connexion au serveur. Assurez-vous que le backend (Flask) est lancé."
            }]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-full relative">
            <div className="flex-1 overflow-y-auto p-4 space-y-4 pb-20">
                {messages.map((msg, index) => (
                    <div
                        key={index}
                        className={cn(
                            "flex w-full mb-4",
                            msg.role === 'user' ? "justify-end" : "justify-start"
                        )}
                    >
                        <div
                            className={cn(
                                "rounded-lg px-4 py-2 max-w-[80%]",
                                msg.role === 'user'
                                    ? "bg-blue-600 text-white"
                                    : "bg-gray-100 dark:bg-gray-800 text-gray-800 dark:text-gray-100 border border-gray-200 dark:border-gray-700"
                            )}
                        >
                            <div className={`prose dark:prose-invert max-w-none text-sm leading-relaxed 
                                ${msg.role === 'user' ? 'prose-p:text-white prose-headings:text-white prose-strong:text-white prose-li:text-white' : 'prose-headings:text-blue-900 prose-strong:text-blue-700 prose-a:text-blue-600'}
                                prose-table:border-separate prose-table:border-spacing-0 prose-table:w-full prose-table:shadow-md prose-table:rounded-lg prose-table:overflow-hidden prose-table:my-6
                                prose-thead:bg-blue-600 prose-th:text-white prose-th:font-semibold prose-th:p-3 prose-th:text-left
                                prose-td:border-b prose-td:border-gray-200 prose-td:p-3 prose-td:bg-white dark:prose-td:bg-gray-800 dark:prose-td:border-gray-700
                                prose-tr:last:prose-td:border-b-0 hover:prose-tr:bg-blue-50/50
                            `}>
                                <ReactMarkdown
                                    remarkPlugins={[remarkGfm]}
                                    rehypePlugins={[rehypeRaw]}
                                    components={{
                                        table: ({ node, ...props }) => (
                                            <div className="overflow-x-auto rounded-lg border border-gray-200 shadow-sm my-4">
                                                <table {...props} className="w-full text-left border-collapse" />
                                            </div>
                                        ),
                                        thead: ({ node, ...props }) => <thead {...props} className="bg-blue-50/50" />,
                                        th: ({ node, ...props }) => <th {...props} className="p-4 font-semibold text-blue-900 border-b border-blue-100" />,
                                        td: ({ node, ...props }) => <td {...props} className="p-4 border-b border-gray-100 align-top" />,
                                        tr: ({ node, ...props }) => <tr {...props} className="even:bg-gray-50/50 hover:bg-blue-50/30 transition-colors" />
                                    }}
                                >
                                    {msg.content}
                                </ReactMarkdown>
                            </div>
                        </div>
                    </div>
                ))}
                {isLoading && (
                    <div className="flex w-full mb-4 justify-start">
                        <div className="bg-gray-100 dark:bg-gray-800 rounded-lg px-4 py-2 border border-gray-200 dark:border-gray-700">
                            <p className="text-sm text-gray-500 animate-pulse">Analyse en cours...</p>
                        </div>
                    </div>
                )}
            </div>

            <div className="p-4 border-t bg-background absolute bottom-0 w-full">
                <form
                    onSubmit={(e) => { e.preventDefault(); handleSend(); }}
                    className="flex space-x-2"
                >
                    <Input
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Posez votre question technique (ex: Norme NF C 15-100)..."
                        className="flex-1"
                    />
                    <Button type="submit" size="icon" disabled={isLoading}>
                        <Send className="h-4 w-4" />
                    </Button>
                </form>
            </div>
        </div>
    );
}
