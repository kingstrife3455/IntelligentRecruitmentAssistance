import React from 'react';
import { UserCircle } from 'lucide-react';

const Layout = ({ children }) => {
    return (
        <div className="min-h-screen bg-gray-50 flex flex-col font-sans text-slate-800">
            <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
                <div className="max-w-[1800px] mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between h-16">
                        <div className="flex items-center gap-3">
                            <div className="bg-indigo-600 p-2 rounded-lg">
                                <UserCircle className="h-6 w-6 text-white" />
                            </div>
                            <div>
                                <h1 className="text-xl font-bold bg-gradient-to-r from-indigo-600 to-indigo-800 bg-clip-text text-transparent">
                                    TalentScout AI
                                </h1>
                                <p className="text-xs text-gray-500 font-medium tracking-wide">INTELLIGENT RECRUITMENT</p>
                            </div>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="hidden md:flex items-center gap-2 text-sm text-gray-600 bg-gray-100 px-3 py-1.5 rounded-full">
                                <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
                                System Operational
                            </div>
                        </div>
                    </div>
                </div>
            </nav>

            <main className="flex-1 max-w-[1800px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {children}
            </main>

            <footer className="bg-white border-t border-gray-200 mt-auto">
                <div className="max-w-[1800px] mx-auto py-6 px-4 sm:px-6 lg:px-8">
                    <p className="text-center text-sm text-gray-400">
                        © {new Date().getFullYear()} TalentScout AI. Compliance-First Recruitment Automation.
                    </p>
                </div>
            </footer>
        </div>
    );
};

export default Layout;
