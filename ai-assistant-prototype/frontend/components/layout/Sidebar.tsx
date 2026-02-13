import React from 'react';
import Link from 'next/link';
import { Home, FileText, Search, Settings, HelpCircle, User } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';

interface SidebarProps extends React.HTMLAttributes<HTMLDivElement> { }

export function Sidebar({ className }: SidebarProps) {
    return (
        <div className={cn("pb-12 w-64 border-r bg-gray-50/40 dark:bg-gray-800/40 h-screen hidden md:block", className)}>
            <div className="space-y-4 py-4">
                <div className="px-4 py-2">
                    <h2 className="mb-2 px-2 text-xl font-bold tracking-tight text-blue-900">
                        Garcia I.A.
                    </h2>
                    <p className="text-xs px-2 text-muted-foreground">
                        Génie Climatique & Électrique
                    </p>
                </div>
                <div className="px-3">
                    <div className="space-y-1">
                        <Link href="/">
                            <Button variant="ghost" className="w-full justify-start">
                                <Home className="mr-2 h-4 w-4" />
                                Accueil
                            </Button>
                        </Link>
                        <Link href="/search">
                            <Button variant="ghost" className="w-full justify-start">
                                <Search className="mr-2 h-4 w-4" />
                                Recherche Documentaire
                            </Button>
                        </Link>
                        <Link href="/generator">
                            <Button variant="ghost" className="w-full justify-start text-blue-600 bg-blue-50 hover:bg-blue-100">
                                <span className="mr-2">⚡</span>
                                Générateur CCTP
                            </Button>
                        </Link>
                    </div>
                </div>
                <div className="px-3 py-2">
                    <h2 className="mb-2 px-4 text-xs font-semibold tracking-tight text-muted-foreground">
                        Historique
                    </h2>
                    <div className="space-y-1">
                        <Button variant="ghost" className="w-full justify-start text-xs truncate">
                            Projet Luma Arles
                        </Button>
                        <Button variant="ghost" className="w-full justify-start text-xs truncate">
                            École Primaire Cassis
                        </Button>
                        <Button variant="ghost" className="w-full justify-start text-xs truncate">
                            Bureaux Alstom
                        </Button>
                    </div>
                </div>
            </div>
            <div className="absolute bottom-4 px-3 w-full">
                <Button variant="outline" className="w-full justify-start">
                    <User className="mr-2 h-4 w-4" />
                    Ingénieur
                </Button>
            </div>
        </div>
    );
}
