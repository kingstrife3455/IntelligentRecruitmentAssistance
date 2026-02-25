import React, { useState, useEffect } from 'react';
import { initiateWorkflow, getStatus, submitReview } from './api';
import Layout from './components/Layout';
import FileUpload from './components/FileUpload';
import CandidateCard from './components/CandidateCard';
import { ArrowRight, Sparkles } from 'lucide-react';

function App() {
  const [jd, setJd] = useState('');
  const [cvFiles, setCvFiles] = useState([]);
  const [candidates, setCandidates] = useState([]); // Array of { id, file, status, data }
  const [globalStatus, setGlobalStatus] = useState('idle'); // idle, processing, completed

  const handleStart = async () => {
    if (!jd || cvFiles.length === 0) return;

    setGlobalStatus('processing');

    // Initialize candidates
    const newCandidates = cvFiles.map(file => ({
      id: null, // Will be set after API call
      file: file,
      status: 'pending',
      data: null
    }));
    setCandidates(newCandidates);

    // Trigger API calls concurrently
    newCandidates.forEach(async (candidate, index) => {
      try {
        const formData = new FormData();
        formData.append('job_description', jd);
        formData.append('cv_file', candidate.file);

        // Update status to uploading
        setCandidates(prev => {
          const updated = [...prev];
          updated[index] = { ...updated[index], status: 'uploading' };
          return updated;
        });

        const response = await initiateWorkflow(formData);

        // Update with candidate ID and processing status
        setCandidates(prev => {
          const updated = [...prev];
          updated[index] = {
            ...updated[index],
            id: response.data.candidate_id,
            status: 'processing'
          };
          return updated;
        });
      } catch (error) {
        console.error(error);
        setCandidates(prev => {
          const updated = [...prev];
          updated[index] = { ...updated[index], status: 'failed' };
          return updated;
        });
      }
    });
  };

  useEffect(() => {
    let interval;
    // Check if any candidate is processing or in review
    const isAnyActive = candidates.some(c => c.id && (c.status === 'processing' || c.status === 'review'));

    if (isAnyActive) {
      interval = setInterval(async () => {
        // Poll status for all active candidates
        const updates = await Promise.all(candidates.map(async (c) => {
          if (!c.id || c.status === 'completed' || c.status === 'failed') return c;

          try {
            const res = await getStatus(c.id);
            const currentStatus = res.data.status;

            let newStatus = c.status;
            if (currentStatus === 'interrupted' || currentStatus === 'review') {
              newStatus = 'review';
            } else if (currentStatus === 'completed') {
              newStatus = 'completed';
            } else if (currentStatus === 'failed') {
              newStatus = 'failed';
            }

            return { ...c, status: newStatus, data: res.data };
          } catch (e) {
            console.error(e);
            return c;
          }
        }));

        setCandidates(updates);

        // Update global status if all finished
        if (updates.every(c => c.status === 'completed' || c.status === 'failed')) {
          setGlobalStatus('completed');
        }

      }, 3000);
    }
    return () => clearInterval(interval);
  }, [candidates]);

  const handleReview = async (candidateId, approved, feedback) => {
    try {
      await submitReview(candidateId, approved, feedback);
      // Optimistic update
      setCandidates(prev => prev.map(c =>
        c.id === candidateId ? { ...c, status: 'processing' } : c
      ));
    } catch (e) {
      console.error(e);
    }
  };

  // Find candidate needing review for modal
  const candidateForReview = candidates.find(c => c.status === 'review');

  return (
    <Layout>


      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Input Panel */}
        <div className="lg:col-span-5 space-y-6">
          <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <div className="mb-6">
              <h2 className="text-xl font-bold text-gray-800 mb-1">New Assessment</h2>
              <p className="text-base text-gray-500">Configure job details and upload resumes.</p>
            </div>

            <div className="space-y-6">
              <div>
                <div className="flex justify-between items-center mb-2">
                  <label className="block text-base font-medium text-gray-700">Job Description</label>
                  <div className="relative">
                    <input
                      type="file"
                      id="jd-upload"
                      className="hidden"
                      accept=".txt,.md"
                      onChange={(e) => {
                        const file = e.target.files[0];
                        if (file) {
                          const reader = new FileReader();
                          reader.onload = (event) => {
                            setJd(event.target.result);
                          };
                          reader.readAsText(file);
                        }
                      }}
                    />
                    <label
                      htmlFor="jd-upload"
                      className="text-sm text-indigo-600 hover:text-indigo-800 cursor-pointer font-medium flex items-center gap-1"
                    >
                      <Sparkles size={14} /> Upload JD (txt)
                    </label>
                  </div>
                </div>
                <textarea
                  className="w-full rounded-xl border-gray-200 bg-gray-50 focus:bg-white focus:border-indigo-500 focus:ring-indigo-500 min-h-[600px] p-4 text-base transition-all resize-y shadow-inner"
                  value={jd}
                  onChange={(e) => setJd(e.target.value)}
                  placeholder="Paste the job description or upload a text file..."
                />
              </div>

              <FileUpload
                label="Candidate CVs"
                accept=".pdf,.txt"
                selectedFile={cvFiles}
                onFileSelect={setCvFiles}
              />

              <button
                onClick={handleStart}
                disabled={!jd || cvFiles.length === 0 || globalStatus === 'processing'}
                className="w-full py-4 px-6 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white rounded-xl font-bold text-lg shadow-lg shadow-indigo-200 hover:shadow-xl hover:scale-[1.02] disabled:opacity-50 disabled:hover:scale-100 transition-all flex items-center justify-center gap-2 group"
              >
                {globalStatus === 'processing' ? (
                  'Processing Batch...'
                ) : (
                  <>
                    <Sparkles className="h-6 w-6" />
                    Start Batch Analysis
                  </>
                )}
                {globalStatus !== 'processing' && <ArrowRight className="h-5 w-5 group-hover:translate-x-1 transition-transform" />}
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Results Grid */}
        <div className="lg:col-span-7 space-y-6">
          {candidates.length === 0 ? (
            <div className="h-[400px] border-2 border-dashed border-gray-200 rounded-2xl flex flex-col items-center justify-center text-center p-8 bg-gray-50/50">
              <div className="bg-white p-4 rounded-full shadow-sm mb-4">
                <Sparkles className="h-10 w-10 text-indigo-300" />
              </div>
              <h3 className="text-xl font-bold text-gray-400">Ready to Analyze</h3>
              <p className="text-base text-gray-400 mt-2 max-w-xs">Upload multiple CVs to perform batch screening and comparison.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-6">
              <h3 className="text-xl font-semibold text-gray-700">Analysis Results ({candidates.length})</h3>
              {candidates.map((candidate, index) => (
                <div key={candidate.id || index} className="relative">
                  {candidate.status !== 'completed' && candidate.status !== 'review' && (
                    <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 flex items-center gap-4">
                      <div className={`h-12 w-12 rounded-full border-2 flex items-center justify-center ${candidate.status === 'failed' ? 'border-red-100' : 'border-indigo-100'}`}>
                        {candidate.status === 'failed' ? (
                          <div className="h-6 w-6 text-red-500 font-bold flex items-center justify-center">!</div>
                        ) : (
                          <div className="h-6 w-6 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
                        )}
                      </div>
                      <div>
                        <h4 className="font-semibold text-gray-800 text-lg">Candidate {index + 1}</h4>
                        <p className={`text-base capitalize ${candidate.status === 'failed' ? 'text-red-600' : 'text-indigo-600'}`}>
                          {candidate.status === 'failed' ? 'Processing Failed' : `${candidate.status}...`}
                        </p>
                      </div>
                      {/* Simple stepper for list item if detailed card not shown yet */}
                      <div className="ml-auto w-1/3">
                        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                          <div className="h-full bg-indigo-500 animate-pulse w-1/2 rounded-full"></div>
                        </div>
                      </div>
                    </div>
                  )}

                  {(candidate.data || candidate.status === 'review') && (
                    <CandidateCard
                      data={candidate.data}
                      status={candidate.status}
                      onReview={(approved, feedback) => handleReview(candidate.id, approved, feedback)}
                    />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}

export default App;

