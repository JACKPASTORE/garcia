"use client"

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Loader2, Zap, FileText, Search, MapPin, Building2, Wind, Factory } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import { Shell } from '@/components/layout/Shell';
import { AssistantPanel } from '@/components/features/AssistantPanel';
import { cn } from '@/lib/utils';

export default function GeneratorPage() {
    const [address, setAddress] = useState('');
    const [result, setResult] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSearch = async () => {
        setLoading(true);
        setError('');
        setResult(null);
        setApsReport(''); setApdReport(''); setProReport('');

        try {
            const response = await fetch('http://localhost:5001/api/building/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ address }),
            });
            const data = await response.json();
            if (data.error) throw new Error(data.error);
            setResult(data);
        } catch (err: any) {
            setError(err.message || 'Erreur inconnue');
        } finally {
            setLoading(false);
        }
    };

    // --- APS GEN ---
    const [loadingAPS, setLoadingAPS] = useState(false);
    const [apsReport, setApsReport] = useState('');
    const handleGenerateAPS = async () => {
        if (!result) return;
        setLoadingAPS(true);
        try {
            const response = await fetch('http://localhost:5001/api/project/aps', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(result),
            });
            const data = await response.json();
            if (data.report) setApsReport(data.report);
        } catch (e) { setError("Erreur APS"); } finally { setLoadingAPS(false); }
    };

    // --- APD GEN ---
    const [loadingAPD, setLoadingAPD] = useState(false);
    const [apdReport, setApdReport] = useState('');
    const handleGenerateAPD = async () => {
        if (!result) return;
        setLoadingAPD(true);
        try {
            const response = await fetch('http://localhost:5001/api/project/apd', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...result, selected_scenario: "PAC Air/Eau" }),
            });
            const data = await response.json();
            if (data.report) setApdReport(data.report);
        } catch (e) { setError("Erreur APD"); } finally { setLoadingAPD(false); }
    };

    // --- PRO GEN ---
    const [loadingPRO, setLoadingPRO] = useState(false);
    const [proReport, setProReport] = useState('');
    const handleGeneratePRO = async () => {
        if (!result || !apdReport) return;
        setLoadingPRO(true);
        try {
            const response = await fetch('http://localhost:5001/api/project/pro', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    building_data: result,
                    apd_report: apdReport
                }),
            });
            const data = await response.json();
            if (data.report) setProReport(data.report);
        } catch (e) { setError("Erreur PRO"); } finally { setLoadingPRO(false); }
    };


    return (
        <Shell assistantPanel={<AssistantPanel />}>
            <div className="p-8 max-w-5xl mx-auto space-y-8">

                {/* Search Header */}
                <div className="bg-white border border-slate-100 rounded-2xl p-8 shadow-sm">
                    <h2 className="text-xl font-bold mb-6 flex items-center gap-3 text-slate-900">
                        <div className="p-2 bg-indigo-50 rounded-lg text-indigo-600">
                            <MapPin size={20} />
                        </div>
                        Localisation du Projet
                    </h2>
                    <div className="flex gap-4">
                        <div className="relative flex-1 group">
                            <Search className="absolute left-4 top-3.5 h-5 w-5 text-slate-400 group-focus-within:text-indigo-500 transition-colors" />
                            <Input
                                placeholder="Entrez une adresse (ex: 10 rue de la Paix...)"
                                className="pl-12 bg-slate-50 border-slate-200 text-lg h-14 rounded-xl text-slate-900 placeholder:text-slate-400 focus-visible:ring-indigo-500/20 focus-visible:border-indigo-500 transition-all focus:bg-white"
                                value={address}
                                onChange={(e) => setAddress(e.target.value)}
                                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                            />
                        </div>
                        <Button
                            size="lg"
                            className="bg-indigo-600 hover:bg-indigo-700 text-white h-14 px-8 rounded-xl font-semibold shadow-lg shadow-indigo-100 transition-all hover:scale-[1.02]"
                            onClick={handleSearch}
                            disabled={loading || !address}
                        >
                            {loading ? <Loader2 className="animate-spin" /> : "Analyser"}
                        </Button>
                    </div>
                    {error && <p className="text-red-500 mt-3 text-sm font-medium flex items-center gap-2"><div className="w-1.5 h-1.5 bg-red-500 rounded-full"></div>{error}</p>}
                </div>

                {/* Building Data Grid */}
                {result && (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-in fade-in slide-in-from-bottom-4">
                        <DataCard title="Bâtiment" icon={<Building2 className="text-blue-500" />}
                            items={[
                                { label: "Localisation", value: result.address },
                                { label: "Construction", value: result.construction_year },
                                { label: "Hauteur", value: `${result.height}m (${result.floors} niv.)` },
                                { label: "Surface", value: `${result.surface || 'N/C'} m²` },
                                { label: "Murs", value: result.wall_material },
                                { label: "Toiture", value: result.roof_material },
                            ]}
                        />
                        <DataCard title="Performance Énergétique" icon={<Zap className="text-yellow-500" />}
                            items={[
                                { label: "Classe DPE", value: result.dpe_energy_class || "N/C", highlight: "bg-yellow-100 text-yellow-700" },
                                { label: "GES", value: result.dpe_ges_class || "N/C" },
                                { label: "Chauffage Actuel", value: result.heating_type },
                                { label: "Énergie", value: result.heating_energy },
                                { label: "Conso. Est.", value: "240 kWh/m²/an" }, // Exemple si non dispo
                            ]}
                        />
                        <DataCard title="Contexte & Climat" icon={<Wind className="text-emerald-500" />}
                            items={[
                                { label: "Zone Climatique", value: result.climate_info?.climate_zone },
                                { label: "DJU (Unifiés)", value: result.climate_info?.dju_chauffage },
                                { label: "Temp. Base", value: "-5°C" }, // A récupérer si possible
                                { label: "Carbone Elec", value: `${result.carbon_ref?.energies?.electricite} kgCO2/kWh` },
                                { label: "Carbone Gaz", value: `${result.carbon_ref?.energies?.gaz} kgCO2/kWh` },
                            ]}
                        />
                    </div>
                )}

                {/* Engineering Workflow Actions */}
                {result && !apsReport && (
                    <div className="flex justify-center py-12">
                        <div className="text-center space-y-4">
                            <p className="text-slate-400">Données récupérées. Prêt pour l'ingénierie.</p>
                            <Button
                                size="lg"
                                className="bg-indigo-600 hover:bg-indigo-500 text-white px-8 py-6 text-lg shadow-lg hover:shadow-indigo-500/20"
                                onClick={handleGenerateAPS}
                                disabled={loadingAPS}
                            >
                                {loadingAPS ? <Loader2 className="mr-2 animate-spin" /> : <Factory className="mr-2" />}
                                Lancer l'Avant-Projet Sommaire (APS)
                            </Button>
                        </div>
                    </div>
                )}

                {/* REPORTS DISPLAY */}
                <div className="space-y-12">
                    {apsReport && <ReportViewer title="Avant-Projet Sommaire (APS)" type="APS" content={apsReport} onNext={!apdReport ? handleGenerateAPD : undefined} nextLabel="Valider & Lancer APD" loadingNext={loadingAPD} />}

                    {apdReport && <ReportViewer title="Avant-Projet Définitif (APD)" type="APD" content={apdReport} onNext={!proReport ? handleGeneratePRO : undefined} nextLabel="Générer Dossier PRO (DCE)" loadingNext={loadingPRO} />}

                    {proReport && <ReportViewer title="Dossier de Consultation (PRO)" type="PRO" content={proReport} />}
                </div>

            </div>
        </Shell>
    );
}


function DataCard({ title, icon, items }: { title: string, icon: React.ReactNode, items: { label: string, value: any, highlight?: boolean }[] }) {
    return (
        <div className="group relative bg-white border border-slate-100 rounded-xl p-6 hover:border-indigo-200 hover:shadow-xl hover:shadow-indigo-50/50 transition-all duration-300">
            <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-indigo-50 rounded-lg text-indigo-600 group-hover:bg-indigo-600 group-hover:text-white transition-colors duration-300">
                    {icon}
                </div>
                <h3 className="text-base font-bold text-slate-900 tracking-tight">{title}</h3>
            </div>

            <div className="grid grid-cols-2 gap-y-4">
                {items.map((item, i) => (
                    <div key={i} className="col-span-2 flex justify-between items-baseline border-b border-slate-50 pb-2 last:border-0 last:pb-0">
                        <span className="text-sm text-slate-400 font-medium">{item.label}</span>
                        <span className={cn("text-sm font-semibold text-slate-700", item.highlight && "text-indigo-600")}>
                            {item.value}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    )
}

function ReportViewer({ title, type, content, onNext, nextLabel, loadingNext }: any) {
    const colorClass = type === 'APS' ? 'indigo' : type === 'APD' ? 'emerald' : 'purple';

    return (
        <div className="animate-in fade-in slide-in-from-bottom-8">
            <div className={`flex items-center justify-between mb-4 px-4 border-l-4 border-${colorClass}-500`}>
                <h3 className={`text-2xl font-bold text-${colorClass}-400`}>{title}</h3>
                <div className="flex gap-2">
                    <Button variant="outline" size="sm" className="border-slate-700 text-slate-400 hover:text-white" onClick={() => window.print()}>PDF</Button>
                </div>
            </div>

            <div className="bg-white text-slate-900 rounded-sm shadow-2xl p-8 min-h-[500px] border border-slate-200 mx-auto max-w-[21cm]">
                <div className="mb-8 border-b-2 border-slate-900 pb-4 flex justify-between items-end">
                    <div>
                        <h1 className="text-2xl font-bold text-slate-900">GARCIA INGÉNIERIE</h1>
                        <p className="text-sm text-slate-500">Dossier Technique : {type}</p>
                    </div>
                    <div className="text-right text-xs text-slate-500">
                        {new Date().toLocaleDateString()}
                    </div>
                </div>
                <div className={`prose max-w-none prose-headings:font-bold prose-h1:text-2xl prose-h2:text-xl prose-h2:mt-6 prose-h2:mb-4 prose-p:text-justify prose-${colorClass}`}>
                    <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeRaw]}>{content}</ReactMarkdown>
                </div>
            </div>

            {onNext && (
                <div className="flex justify-center mt-8">
                    <Button
                        size="lg"
                        className={`bg-${colorClass}-600 hover:bg-${colorClass}-500 text-white font-bold px-8 py-6 rounded-full shadow-lg transform transition hover:scale-105`}
                        onClick={onNext}
                        disabled={loadingNext}
                    >
                        {loadingNext ? <Loader2 className="mr-2 animate-spin" /> : <Zap className="mr-2" />}
                        {nextLabel}
                    </Button>
                </div>
            )}
        </div>
    )
}
