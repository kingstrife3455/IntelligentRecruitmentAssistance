import React, { useState } from 'react';
import { UploadCloud, FileText, X } from 'lucide-react';
import { twMerge } from 'tailwind-merge';

const FileUpload = ({ onFileSelect, selectedFile, label, accept }) => {
    const [isDragging, setIsDragging] = useState(false);

    const handleDragEvent = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setIsDragging(true);
        } else if (e.type === 'dragleave') {
            setIsDragging(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            const files = Array.from(e.dataTransfer.files);
            // If selectedFile is already an array, append? Or replace? 
            // For now, let's append if the user wants, or just replace.
            // The prompt implied "add multiple resumes", usually means "select these ones".
            // Let's replace for simplicity or handle accumulation if desired. 
            // Current App.jsx expects an array.

            // Let's allow accumulation to be user friendly
            const currentFiles = Array.isArray(selectedFile) ? selectedFile : [];
            onFileSelect([...currentFiles, ...files]);
        }
    };

    const handleFileInput = (e) => {
        if (e.target.files && e.target.files.length > 0) {
            const files = Array.from(e.target.files);
            const currentFiles = Array.isArray(selectedFile) ? selectedFile : [];
            onFileSelect([...currentFiles, ...files]);
        }
    };

    const removeFile = (indexToRemove) => {
        if (Array.isArray(selectedFile)) {
            const newFiles = selectedFile.filter((_, index) => index !== indexToRemove);
            onFileSelect(newFiles);
        }
    };

    const clearAll = () => {
        onFileSelect([]);
    };

    const hasFiles = Array.isArray(selectedFile) && selectedFile.length > 0;

    return (
        <div className="w-full">
            <label className="block text-sm font-semibold text-gray-700 mb-2">{label}</label>

            {!hasFiles ? (
                <div
                    onDragEnter={handleDragEvent}
                    onDragOver={handleDragEvent}
                    onDragLeave={handleDragEvent}
                    onDrop={handleDrop}
                    className={twMerge(
                        "relative group w-full h-40 rounded-xl border-2 border-dashed transition-all duration-300 flex flex-col items-center justify-center cursor-pointer",
                        isDragging
                            ? "border-indigo-500 bg-indigo-50 scale-[1.01]"
                            : "border-gray-300 bg-gray-50 hover:bg-white hover:border-gray-400"
                    )}
                >
                    <input
                        type="file"
                        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                        onChange={handleFileInput}
                        accept={accept}
                        multiple
                    />
                    <div className="bg-white p-3 rounded-full shadow-sm mb-3 group-hover:scale-110 transition-transform">
                        <UploadCloud className={twMerge("h-6 w-6", isDragging ? "text-indigo-600" : "text-gray-400")} />
                    </div>
                    <p className="text-sm font-medium text-gray-700">
                        <span className="text-indigo-600">Click to upload</span> or drag and drop
                    </p>
                    <p className="text-xs text-gray-400 mt-1">PDF or TXT (Max 10MB)</p>
                </div>
            ) : (
                <div className="space-y-3 animate-in fade-in slide-in-from-bottom-2">
                    <div className="flex justify-end">
                        <button
                            onClick={clearAll}
                            className="text-xs text-red-500 hover:text-red-700 font-medium hover:underline flex items-center gap-1"
                        >
                            <X size={12} /> Clear all files
                        </button>
                    </div>

                    <div className="max-h-60 overflow-y-auto space-y-2 pr-1 scrollbar-thin">
                        {selectedFile.map((file, index) => (
                            <div key={`${file.name}-${index}`} className="w-full p-3 rounded-xl border border-indigo-100 bg-indigo-50/50 flex items-center justify-between group hover:border-indigo-200 transition-all">
                                <div className="flex items-center gap-3 overflow-hidden">
                                    <div className="bg-white p-2 rounded-lg shadow-sm text-indigo-600">
                                        <FileText size={20} />
                                    </div>
                                    <div className="min-w-0">
                                        <p className="text-sm font-semibold text-gray-900 truncate max-w-[200px]">{file.name}</p>
                                        <p className="text-xs text-gray-500">{(file.size / 1024).toFixed(0)} KB</p>
                                    </div>
                                </div>
                                <button
                                    onClick={() => removeFile(index)}
                                    className="p-1.5 hover:bg-white rounded-full transition-colors text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100"
                                    title="Remove file"
                                >
                                    <X size={16} />
                                </button>
                            </div>
                        ))}
                    </div>

                    {/* Add more button */}
                    <div className="relative group w-full py-3 border-2 border-dashed border-gray-200 rounded-lg hover:border-indigo-300 hover:bg-indigo-50/30 transition-all cursor-pointer flex items-center justify-center gap-2">
                        <input
                            type="file"
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                            onChange={handleFileInput}
                            accept={accept}
                            multiple
                        />
                        <UploadCloud size={16} className="text-gray-400 group-hover:text-indigo-500" />
                        <span className="text-sm text-gray-500 group-hover:text-indigo-600 font-medium">Add more files</span>
                    </div>
                </div>
            )}
        </div>
    );
};

export default FileUpload;
