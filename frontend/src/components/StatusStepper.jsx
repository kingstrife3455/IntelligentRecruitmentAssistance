import React from 'react';
import { CheckCircle2, Circle, Loader2, AlertCircle } from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

const steps = [
    { id: 'job_analyzer', label: 'Job Analysis' },
    { id: 'anonymizer', label: 'Anonymization' },
    { id: 'screener', label: 'Screening' },
    { id: 'verifier', label: 'Verification' },
    { id: 'completed', label: 'Final Report' }
];

// Helper to determine step state
const getStepState = (stepId, currentStatus) => {
    // This is a simplified mapping. In a real app we'd map graph nodes to these steps explicitly.
    // For now, we infer based on the linear progression.
    const statusOrder = ['job_analyzer', 'anonymizer', 'screener', 'verifier', 'human_review', 'completed'];

    // Map 'processing' to start, 'review' to verification/human_review
    let activeIndex = -1;

    // We rely on the parent passing a mapped 'currentStep' prop or inference
    // But since backend returns generic 'processing', we might just animate the current active one 
    // if we had granular status.

    // For this MVP, we might rely on the 'status' text from backend if it provided node names.
    // Since it doesn't always, we'll try to map "review" to verification step.

    return 'pending';
};

const StatusStepper = ({ status, data }) => {
    // Map high level status to step index
    let activeStepIndex = 0;

    if (status === 'processing') activeStepIndex = 1; // Generic processing
    if (data?.verification_status && data.verification_status !== 'Pending') activeStepIndex = 3;
    if (status === 'review') activeStepIndex = 3;
    if (status === 'completed') activeStepIndex = 4;
    if (status === 'idle') activeStepIndex = -1;

    return (
        <div className="w-full py-6">
            <div className="flex items-center justify-between w-full">
                {steps.map((step, index) => {
                    const isActive = index === activeStepIndex;
                    const isCompleted = index < activeStepIndex;
                    const isPending = index > activeStepIndex;

                    return (
                        <div key={step.id} className="flex-1 relative flex flex-col items-center">
                            {/* Connector Line */}
                            {index !== 0 && (
                                <div className={twMerge(
                                    "absolute top-5 left-[-50%] right-[50%] h-1 w-full -z-10",
                                    isCompleted || isActive ? "bg-indigo-600" : "bg-gray-200"
                                )} />
                            )}

                            <div className={twMerge(
                                "w-10 h-10 rounded-full flex items-center justify-center border-2 transition-all duration-300 bg-white",
                                isCompleted ? "border-indigo-600 bg-indigo-600 text-white" :
                                    isActive ? "border-indigo-600 text-indigo-600 animate-pulse ring-4 ring-indigo-100" :
                                        "border-gray-300 text-gray-300"
                            )}>
                                {isCompleted ? (
                                    <CheckCircle2 size={20} />
                                ) : isActive ? (
                                    <Loader2 size={20} className="animate-spin" />
                                ) : (
                                    <Circle size={20} />
                                )}
                            </div>
                            <span className={twMerge(
                                "mt-2 text-xs font-semibold uppercase tracking-wider",
                                isActive || isCompleted ? "text-indigo-600" : "text-gray-400"
                            )}>
                                {step.label}
                            </span>
                        </div>
                    );
                })}
            </div>

            {status === 'processing' && (
                <div className="mt-8 flex justify-center">
                    <div className="bg-indigo-50 text-indigo-700 px-4 py-2 rounded-full text-sm font-medium flex items-center gap-2">
                        <Loader2 className="animate-spin h-4 w-4" />
                        AI Agent is processing candidate data...
                    </div>
                </div>
            )}

            {status === 'failed' && (
                <div className="mt-8 flex justify-center">
                    <div className="bg-red-50 text-red-700 px-4 py-2 rounded-full text-sm font-medium flex items-center gap-2">
                        <AlertCircle className="h-4 w-4" />
                        Process failed. Please try again.
                    </div>
                </div>
            )}
        </div>
    );
};

export default StatusStepper;
