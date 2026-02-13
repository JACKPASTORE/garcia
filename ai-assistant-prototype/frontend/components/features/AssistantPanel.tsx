import { useState, useRef, useEffect } from "react";
import { Send, Bot, User, Sparkles, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";

interface Message {
    id: string;
    role: "assistant" | "user";
    content: string;
    timestamp: Date;
}

export function AssistantPanel() {
    const [input, setInput] = useState("");
    const [messages, setMessages] = useState<Message[]>([
        {
            id: "1",
            role: "assistant",
            content: "Bonjour. Je suis prêt à analyser vos documents et à vous assister dans la production des pièces techniques (CCTP, DPGF). Sur quel projet travaillons-nous ?",
            timestamp: new Date()
        }
    ]);
    const [isTyping, setIsTyping] = useState(false);
    const scrollRef = useRef<HTMLDivElement>(null);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMsg: Message = {
            id: Date.now().toString(),
            role: "user",
            content: input,
            timestamp: new Date()
        };

        setMessages(prev => [...prev, userMsg]);
        setInput("");
        setIsTyping(true);

        try {
            const response = await fetch("http://localhost:5001/api/query", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query: userMsg.content })
            });

            if (!response.ok) throw new Error("Network response was not ok");

            const data = await response.json();

            const aiMsg: Message = {
                id: (Date.now() + 1).toString(),
                role: "assistant",
                content: data.response,
                timestamp: new Date()
            };
            setMessages(prev => [...prev, aiMsg]);
        } catch (error) {
            console.error("Error calling AI:", error);
            const errorMsg: Message = {
                id: (Date.now() + 1).toString(),
                role: "assistant",
                content: "Désolé, je n'arrive pas à joindre le cerveau de Garcia (Erreur connexion backend 5001).",
                timestamp: new Date()
            };
            setMessages(prev => [...prev, errorMsg]);
        } finally {
            setIsTyping(false);
        }
    };

    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        setMounted(true);
    }, []);

    if (!mounted) return null; // Avoid hydration mismatch

    return (
        <div className="flex flex-col h-full bg-white border-l border-gray-100">
            {/* Header */}
            <div className="h-14 border-b border-gray-100 flex items-center justify-between px-4 shrink-0 bg-white">
                <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-full bg-indigo-50 flex items-center justify-center border border-indigo-100">
                        <Bot size={16} className="text-indigo-600" />
                    </div>
                    <div>
                        <h3 className="text-sm font-semibold text-slate-800">Assistant Ingénieur</h3>
                        <div className="flex items-center gap-1.5">
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                            <span className="text-xs text-slate-500">En ligne</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Messages */}
            <ScrollArea className="flex-1 p-6 bg-white">
                <div className="flex flex-col gap-8">
                    {messages.map((msg) => (
                        <div key={msg.id} className="group flex gap-4 animate-in fade-in slide-in-from-bottom-2 duration-300">
                            <div className={cn(
                                "w-8 h-8 rounded-lg flex items-center justify-center shrink-0 border shadow-sm transition-colors",
                                msg.role === "assistant"
                                    ? "bg-white border-slate-100 text-indigo-600"
                                    : "bg-slate-900 border-slate-900 text-white"
                            )}>
                                {msg.role === "assistant" ? <Sparkles size={14} /> : <User size={14} />}
                            </div>
                            <div className="flex flex-col gap-1.5 max-w-[85%]">
                                <div className="flex items-baseline gap-2">
                                    <span className="text-sm font-semibold text-slate-900">
                                        {msg.role === "assistant" ? "Assistant Garcia" : "Vous"}
                                    </span>
                                    <span className="text-[10px] text-slate-400 font-medium">
                                        {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                    </span>
                                </div>
                                <div className={cn(
                                    "text-sm leading-relaxed text-slate-600 font-normal",
                                    msg.role === "user" && "text-slate-800"
                                )}>
                                    {msg.content}
                                </div>
                            </div>
                        </div>
                    ))}
                    {isTyping && (
                        <div className="flex gap-4">
                            <div className="w-8 h-8 rounded-lg bg-white border border-slate-100 text-indigo-600 flex items-center justify-center shrink-0 shadow-sm">
                                <Sparkles size={14} />
                            </div>
                            <div className="flex flex-col gap-2">
                                <span className="text-sm font-semibold text-slate-900">Assistant Garcia</span>
                                <div className="flex items-center gap-1 h-5">
                                    <div className="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                                    <div className="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                                    <div className="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce"></div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </ScrollArea>

            {/* Input Area */}
            <div className="p-4 bg-white/80 backdrop-blur border-t border-slate-100">
                <div className="relative group">
                    <Input
                        placeholder="Posez une question..."
                        className="bg-slate-50 border-slate-200 hover:border-slate-300 text-slate-900 pr-12 h-11 rounded-lg focus-visible:ring-indigo-500/20 focus-visible:border-indigo-500 placeholder:text-slate-400 font-normal transition-all"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={(e) => e.key === "Enter" && handleSend()}
                    />
                    <Button
                        size="icon"
                        className="absolute right-1 top-1 h-9 w-9 bg-white text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-md transition-all border border-transparent hover:border-indigo-100"
                        onClick={handleSend}
                    >
                        <Send size={16} />
                    </Button>
                </div>
            </div>
        </div>
    );
}
