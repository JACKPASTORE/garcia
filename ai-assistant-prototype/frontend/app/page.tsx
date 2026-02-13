import { Sidebar } from "@/components/layout/Sidebar";
import { ChatArea } from "@/components/features/ChatArea";

export default function Home() {
  return (
    <main className="flex min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 font-sans">
      <Sidebar />
      <div className="flex-1 flex flex-col h-screen">
        <header className="h-16 border-b bg-white dark:bg-gray-900 flex items-center px-6 justify-between">
          <h1 className="text-xl font-semibold text-gray-800 dark:text-white">Assistant Prescripteur v0.1</h1>
          <div className="text-sm text-gray-500">
            Connecté à la base Garcia
          </div>
        </header>
        <div className="flex-1 overflow-hidden">
          <ChatArea />
        </div>
      </div>
    </main>
  );
}
