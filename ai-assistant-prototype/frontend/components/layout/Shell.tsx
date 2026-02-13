import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Menu, Briefcase, FileText, Settings, Database, MessageSquare, Bell } from "lucide-react";
import { ResizableHandle, ResizablePanel, ResizablePanelGroup } from "@/components/ui/resizable";

interface ShellProps {
    children: React.ReactNode;
    assistantPanel?: React.ReactNode;
}

export function Shell({ children, assistantPanel }: ShellProps) {
    return (
        <div className="flex h-screen w-full bg-slate-50 text-slate-900 overflow-hidden font-sans">
            {/* Sidebar (Desktop) */}
            <aside className="hidden w-16 flex-col items-center border-r border-gray-200 bg-white py-4 md:flex z-50 shadow-sm">
                <div className="mb-8 p-2 bg-indigo-600 rounded-lg shadow-indigo-200 shadow-lg">
                    <span className="text-xl font-bold text-white">G</span>
                </div>
                <nav className="flex flex-1 flex-col items-center gap-4">
                    <NavItem icon={<Briefcase size={20} />} label="Projets" href="/projects" active />
                    <NavItem icon={<Database size={20} />} label="Données" href="/data" />
                    <NavItem icon={<FileText size={20} />} label="Modèles" href="/templates" />
                </nav>
                <div className="flex flex-col items-center gap-4 mt-auto">
                    <NavItem icon={<Settings size={20} />} label="Réglages" href="/settings" />
                    <div className="relative">
                        <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center border border-slate-200">
                            <span className="text-xs font-medium text-slate-600">AP</span>
                        </div>
                        <div className="absolute bottom-0 right-0 w-2.5 h-2.5 bg-green-500 rounded-full border-2 border-white"></div>
                    </div>
                </div>
            </aside>

            {/* Main Content Area (Resizable) */}
            <main className="flex-1 flex flex-col min-w-0 bg-white">
                <ResizablePanelGroup direction="horizontal">
                    {/* Work Area */}
                    <ResizablePanel defaultSize={65} minSize={30}>
                        <div className="h-full flex flex-col bg-white">
                            {/* Top Bar */}
                            <header className="h-14 border-b border-slate-100 bg-white flex items-center justify-between px-6 shrink-0 z-10">
                                <div className="flex items-center gap-2 text-sm">
                                    <Briefcase size={16} className="text-slate-400" />
                                    <span className="text-slate-300">/</span>
                                    <span className="text-slate-900 font-semibold tracking-tight">Réhabilitation Endoume</span>
                                    <span className="text-slate-300">/</span>
                                    <span className="text-indigo-600 font-medium bg-indigo-50 px-2 py-0.5 rounded-md">Générateur CCTP</span>
                                </div>
                                <div className="flex items-center gap-2">
                                    <Button variant="ghost" size="icon" className="text-slate-400 hover:text-slate-900 hover:bg-slate-50 rounded-lg">
                                        <Bell size={18} />
                                    </Button>
                                    <Button size="sm" className="bg-slate-900 hover:bg-slate-800 text-white font-medium shadow-sm hover:shadow-md transition-all rounded-lg">
                                        Exporter PDF
                                    </Button>
                                </div>
                            </header>

                            {/* Page Content */}
                            <ScrollArea className="flex-1">
                                {children}
                            </ScrollArea>
                        </div>
                    </ResizablePanel>

                    <ResizableHandle withHandle className="bg-slate-50 border-l border-slate-100" />

                    {/* Assistant Panel */}
                    <ResizablePanel defaultSize={35} minSize={20} maxSize={50} className="bg-white">
                        {assistantPanel}
                    </ResizablePanel>
                </ResizablePanelGroup>
            </main>
        </div>
    );
}

function NavItem({ icon, label, href, active }: { icon: React.ReactNode, label: string, href: string, active?: boolean }) {
    return (
        <Link href={href} className={cn(
            "p-3 rounded-xl transition-all duration-200 group relative",
            active ? "bg-indigo-50 text-indigo-600 shadow-sm" : "text-slate-400 hover:bg-slate-50 hover:text-slate-600"
        )}>
            {icon}
            <span className="absolute left-14 bg-slate-800 text-white px-2 py-1 rounded text-xs opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-50 pointer-events-none shadow-lg">
                {label}
            </span>
        </Link>
    )
}
