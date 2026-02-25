import React from 'react';
import { CheckCircle, XCircle, AlertTriangle, Shield, FileText, User, Briefcase, Lock } from 'lucide-react';

import { sendChatMessage } from '../api';

const CandidateCard = ({ data, status, onReview }) => {
    const [feedback, setFeedback] = React.useState('');
    const [chatHistory, setChatHistory] = React.useState([]);
    const [currentMessage, setCurrentMessage] = React.useState('');
    const [isChatting, setIsChatting] = React.useState(false);

    const handleSendMessage = async () => {
        if (!currentMessage.trim()) return;

        const newMessage = { role: 'user', content: currentMessage };
        setChatHistory(prev => [...prev, newMessage]);
        setCurrentMessage('');
        setIsChatting(true);

        try {
            const response = await sendChatMessage(data.candidate_id, currentMessage);
            setChatHistory(prev => [...prev, { role: 'assistant', content: response.data.answer }]);
        } catch (error) {
            console.error("Chat Error:", error);
            setChatHistory(prev => [...prev, { role: 'assistant', content: "Sorry, I encountered an error answering that." }]);
        } finally {
            setIsChatting(false);
        }
    };

    if (!data && status !== 'completed' && status !== 'review') return null;

    const score = data?.score || 0;
    const isVerified = data?.verification_status === 'Verified';
    const isSecurityFlagged = data?.is_flagged_security;

    if (isSecurityFlagged) {
        return (
            <div className="bg-white rounded-2xl p-6 shadow-sm border-2 border-red-500 relative overflow-hidden">
                <div className="absolute top-0 left-0 w-full h-2 bg-red-500"></div>
                <div className="flex items-start gap-4 mb-6">
                    <div className="p-3 bg-red-100 rounded-full">
                        <AlertTriangle className="h-8 w-8 text-red-600" />
                    </div>
                    <div>
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            Security Alert Triggered
                            <span className="px-3 py-1 bg-red-100 text-red-700 text-xs font-bold rounded-full uppercase tracking-wide">Blocked</span>
                        </h3>
                        <p className="text-red-600 font-medium mt-1">Processing halted due to potential prompt injection attempt.</p>
                    </div>
                </div>

                <div className="bg-red-50 rounded-xl p-6 border border-red-100 mb-6">
                    <h4 className="font-bold text-red-800 mb-2 flex items-center gap-2">
                        <Lock className="h-4 w-4" /> Detection Reason
                    </h4>
                    <p className="text-red-700 font-mono text-sm bg-white p-3 rounded-lg border border-red-200">
                        {data?.security_reason || "Malicious pattern detected in CV content."}
                    </p>
                </div>

                <div className="flex justify-end">
                    <button
                        disabled
                        className="px-6 py-3 bg-gray-100 text-gray-400 rounded-xl font-bold flex items-center gap-2 cursor-not-allowed"
                    >
                        <XCircle className="h-5 w-5" />
                        Candidate Rejected (Security)
                    </button>
                </div>
            </div>
        );
    }

    // Determine color based on score
    const scoreColor = score >= 80 ? 'text-green-600' : score >= 60 ? 'text-yellow-600' : 'text-red-600';

    return (
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden animate-in fade-in slide-in-from-bottom-4 duration-700">
            <div className="bg-gradient-to-r from-gray-50 to-white px-6 py-4 border-b border-gray-100 flex justify-between items-center">
                <h3 className="text-lg font-bold text-gray-800 flex items-center gap-2">
                    <User className="h-5 w-5 text-indigo-500" />
                    Candidate Analysis
                </h3>
                <div className={`px-3 py-1 rounded-full text-sm font-bold uppercase tracking-wider ${data?.is_shortlisted ? 'bg-indigo-100 text-indigo-700' : 'bg-gray-100 text-gray-500'
                    }`}>
                    {data?.is_shortlisted ? 'Shortlisted' : 'Processed'}
                </div>
            </div>

            <div className="p-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {/* Score Card */}
                <div className="bg-gray-50 rounded-xl p-4 flex flex-col items-center justify-center text-center border border-gray-100">
                    <span className="text-base text-gray-500 font-medium mb-2">Match Score</span>
                    <div className={`text-4xl font-extrabold ${scoreColor}`}>
                        {score}%
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-1.5 mt-3 overflow-hidden">
                        <div
                            className={`h-1.5 rounded-full ${score >= 80 ? 'bg-green-500' : score >= 60 ? 'bg-yellow-500' : 'bg-red-500'}`}
                            style={{ width: `${score}%` }}
                        ></div>
                    </div>
                </div>

                {/* Verification Status */}
                <div className="bg-gray-50 rounded-xl p-4 flex flex-col items-center justify-center text-center border border-gray-100">
                    <span className="text-base text-gray-500 font-medium mb-2">Verification</span>
                    <div className="flex items-center gap-2 mt-1">
                        {data?.verification_status === "Verified" ? (
                            <>
                                <Shield className="h-8 w-8 text-green-500" />
                                <span className="text-lg font-bold text-green-700">Verified</span>
                            </>
                        ) : (
                            <>
                                <AlertTriangle className="h-8 w-8 text-yellow-500" />
                                <span className="text-lg font-bold text-yellow-700">Flagged</span>
                            </>
                        )}
                    </div>
                    <p className="text-sm text-gray-400 mt-2">Background checks completed</p>
                </div>

                {/* JD Compliance Status */}
                <div className="bg-gray-50 rounded-xl p-4 flex flex-col items-center justify-center text-center border border-gray-100">
                    <span className="text-base text-gray-500 font-medium mb-2">JD Compliance</span>
                    <div className="flex items-center gap-2 mt-1">
                        {data?.jd_compliance?.compliant !== false ? (
                            <>
                                <CheckCircle className="h-8 w-8 text-green-500" />
                                <span className="text-lg font-bold text-green-700">Compliant</span>
                            </>
                        ) : (
                            <>
                                <AlertTriangle className="h-8 w-8 text-red-500" />
                                <span className="text-lg font-bold text-red-700">{data?.jd_compliance?.issues?.length || 1} Issues</span>
                            </>
                        )}
                    </div>
                    <p className="text-sm text-gray-400 mt-2">HR Guidelines Check</p>
                </div>

                {/* Recommendation */}
                <div className="bg-gray-50 rounded-xl p-4 flex flex-col items-center justify-center text-center border border-gray-100">
                    <span className="text-base text-gray-500 font-medium mb-2">Recommendation</span>
                    <span className={`text-lg font-bold ${score < 50 ? 'text-red-600' : 'text-gray-800'}`}>
                        {data?.is_shortlisted
                            ? "Proceed to Interview"
                            : (score < 50 ? "Rejection Recommended" : "Review Required")
                        }
                    </span>
                </div>
            </div>

            {/* Report Content */}
            <div className="px-6 pb-6">
                <div className="bg-slate-50 rounded-xl p-4 border border-slate-100">
                    <h4 className="text-base font-semibold text-gray-700 mb-3 flex items-center gap-2">
                        <FileText className="h-5 w-5" />
                        Executive Summary
                    </h4>
                    <div className="text-base text-gray-600 leading-relaxed max-h-[600px] overflow-y-auto pr-2 scrollbar-thin">
                        <pre className="whitespace-pre-wrap font-sans">{data?.report || "Generatng report..."}</pre>
                    </div>
                </div>
            </div>

            {/* Interactive Chat Section */}
            {(status === 'review' || status === 'completed') && (
                <div className="px-6 pb-6 pt-2">
                    <div className="bg-white rounded-xl border border-indigo-100 overflow-hidden shadow-sm">
                        <div className="bg-indigo-50 px-4 py-3 border-b border-indigo-100 flex items-center justify-between">
                            <h4 className="text-sm font-bold text-indigo-900 flex items-center gap-2">
                                <User className="h-4 w-4" /> Chat with HR Assistant
                            </h4>
                            <span className="text-xs text-indigo-500 font-medium px-2 py-1 bg-white rounded-full">Anonymized CV Context</span>
                        </div>

                        <div className="h-48 overflow-y-auto p-4 bg-slate-50 flex flex-col gap-3 scrollbar-thin">
                            {chatHistory.length === 0 ? (
                                <div className="text-center text-gray-400 text-sm my-auto">
                                    Ask specific questions about the candidate based on their CV.<br />
                                    (e.g., "How many years of Python experience do they have?")
                                </div>
                            ) : (
                                chatHistory.map((msg, idx) => (
                                    <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                                        <div className={`max-w-[80%] rounded-xl px-4 py-2 text-sm ${msg.role === 'user'
                                            ? 'bg-indigo-600 text-white rounded-br-sm'
                                            : 'bg-white text-gray-700 border border-gray-200 rounded-bl-sm shadow-sm'
                                            }`}>
                                            {msg.content}
                                        </div>
                                    </div>
                                ))
                            )}
                            {isChatting && (
                                <div className="flex justify-start">
                                    <div className="bg-white border border-gray-200 rounded-xl rounded-bl-sm px-4 py-3 shadow-sm flex gap-1">
                                        <div className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce"></div>
                                        <div className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce delay-75"></div>
                                        <div className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce delay-150"></div>
                                    </div>
                                </div>
                            )}
                        </div>

                        <div className="p-3 bg-white border-t border-gray-100 flex gap-2">
                            <input
                                type="text"
                                className="flex-1 rounded-lg border-gray-200 text-sm focus:border-indigo-500 focus:ring-indigo-500"
                                placeholder="Ask a question..."
                                value={currentMessage}
                                onChange={(e) => setCurrentMessage(e.target.value)}
                                onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                                disabled={isChatting}
                            />
                            <button
                                onClick={handleSendMessage}
                                disabled={isChatting || !currentMessage.trim()}
                                className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
                            >
                                Send
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Manager Action Section - Inline */}
            {status === 'review' && (
                <div className="px-6 pb-6 pt-0 animate-in slide-in-from-top-2">
                    <div className="bg-yellow-50 rounded-xl p-6 border border-yellow-100">
                        <div className="flex items-start gap-3 mb-4">
                            <AlertTriangle className="h-6 w-6 text-yellow-600 mt-0.5" />
                            <div>
                                <h3 className="font-bold text-yellow-800 text-lg">Manager's Action Required</h3>
                                <p className="text-base text-yellow-700">Review the analysis and decide how to proceed.</p>
                            </div>
                        </div>

                        <div className="space-y-4">
                            <textarea
                                className="w-full rounded-lg border-yellow-200 bg-white p-3 text-base focus:border-yellow-500 focus:ring-yellow-500 min-h-[80px]"
                                placeholder="Enter feedback if requesting a revision (e.g., 'Check for specific certification')..."
                                value={feedback}
                                onChange={(e) => setFeedback(e.target.value)}
                            />

                            <div className="flex gap-3 justify-end">
                                <button
                                    onClick={() => onReview(false, "Rejected")}
                                    className="px-5 py-2.5 bg-red-50 border border-red-200 text-red-700 rounded-lg hover:bg-red-100 font-medium transition-colors text-base"
                                >
                                    Reject Candidate
                                </button>
                                <button
                                    onClick={() => onReview(false, feedback)}
                                    className="px-5 py-2.5 bg-white border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 hover:text-gray-900 font-medium transition-colors text-base"
                                >
                                    Request Revision
                                </button>
                                <button
                                    onClick={() => onReview(true, feedback)}
                                    className="px-5 py-2.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium shadow-sm shadow-indigo-200 transition-colors text-base"
                                >
                                    Approve Candidate
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CandidateCard;
