import React, { useState } from 'react';
import { Upload, FileText, Briefcase, Sparkles, Check, AlertCircle } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Textarea } from '../components/ui/Textarea';
import { useAuth } from '../contexts/AuthContext';
import api from '../lib/api';
import { ScreeningResponse } from '../types/api';

interface ScreenResumeProps {
  onNavigate: (page: string, data?: any) => void;
}

export const ScreenResume: React.FC<ScreenResumeProps> = ({ onNavigate }) => {
  const { user } = useAuth();
  const [step, setStep] = useState(1);
  const [jobDescription, setJobDescription] = useState('');
  const [resumeText, setResumeText] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  const handleFileUpload = async (file: File) => {
    setUploadedFile(file);
    setError('');

    // Check if file is PDF
    if (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')) {
      // For PDFs, we'll upload directly to the API which handles PDF extraction
      // The resume text will be extracted on the server side
      setResumeText(`[PDF File: ${file.name}]`);
      return;
    }

    // For text files, read and display the content
    const reader = new FileReader();
    reader.onload = (e) => {
      const text = e.target?.result as string;
      setResumeText(text);
    };
    reader.onerror = () => {
      setError('Failed to read file. Please try again.');
    };
    reader.readAsText(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileUpload(file);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileUpload(file);
    }
  };

  const handleScreenResume = async () => {
    setLoading(true);
    setError('');

    try {
      let response: ScreeningResponse;

      // Check if a PDF file was uploaded
      if (uploadedFile && (
        uploadedFile.type === 'application/pdf' || 
        uploadedFile.name.toLowerCase().endsWith('.pdf')
      )) {
        // Upload PDF file directly - backend handles PDF extraction
        response = await api.screenResumeWithFile(jobDescription, uploadedFile);
      } else {
        // Use text-based screening for non-PDF files
        response = await api.screenResume({
          job_description: jobDescription,
          resume_text: resumeText,
        });
      }

      // Convert API response to format expected by Results page
      const screeningRecord = {
        id: `screening-${Date.now()}`,
        user_id: user?.id,
        resume_text: resumeText,
        job_description: jobDescription,
        overall_score: Math.round(response.final_score * 100), // Convert 0.88 to 88
        shortlist: response.shortlist,
        decision: response.decision,
        reasoning: response.reasoning,
        skill_match_score: response.skill_match_score,
        experience_score: response.experience_score,
        project_score: response.project_score,
        bias_detected: response.bias_detected,
        matched_skills: response.matched_skills,
        missing_skills: response.missing_skills,
        ai_explanation: response.explanation,
        created_at: new Date().toISOString(),
      };

      onNavigate('results', screeningRecord);
    } catch (err: any) {
      console.error('Error screening resume:', err);
      setError(err.message || 'Failed to screen resume. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full animate-fadeIn">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Screen Resume</h1>
        <p className="text-gray-600">AI-powered resume analysis in seconds</p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 flex items-center">
          <AlertCircle size={20} className="mr-2" />
          {error}
        </div>
      )}

      <div className="flex items-center justify-center mb-8">
        {[1, 2, 3].map((i) => (
          <React.Fragment key={i}>
            <div className="flex flex-col items-center">
              <div
                className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold transition-all ${
                  step >= i
                    ? 'bg-blue-600 text-white shadow-lg scale-110'
                    : 'bg-gray-200 text-gray-500'
                }`}
              >
                {step > i ? <Check size={20} /> : i}
              </div>
              <span className="text-xs mt-2 font-medium text-gray-600">
                {i === 1 ? 'Job Details' : i === 2 ? 'Upload Resume' : 'Review'}
              </span>
            </div>
            {i < 3 && (
              <div
                className={`w-24 h-1 mb-6 mx-2 transition-all ${
                  step > i ? 'bg-blue-600' : 'bg-gray-200'
                }`}
              />
            )}
          </React.Fragment>
        ))}
      </div>

      {step === 1 && (
        <Card className="p-8 animate-slideUp">
          <div className="flex items-center space-x-3 mb-6">
            <div className="bg-blue-50 p-3 rounded-lg">
              <Briefcase className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Job Description</h2>
              <p className="text-sm text-gray-600">Enter the job requirements</p>
            </div>
          </div>

          <Textarea
            label="Job Description"
            placeholder="Enter the job description, required skills, and qualifications..."
            rows={10}
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            className="mb-6"
          />

          <Button
            variant="primary"
            size="lg"
            className="w-full"
            onClick={() => setStep(2)}
            disabled={!jobDescription.trim()}
          >
            Continue to Upload Resume
          </Button>
        </Card>
      )}

      {step === 2 && (
        <Card className="p-8 animate-slideUp">
          <div className="flex items-center space-x-3 mb-6">
            <div className="bg-blue-50 p-3 rounded-lg">
              <Upload className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Upload Resume</h2>
              <p className="text-sm text-gray-600">Drag and drop or paste resume text</p>
            </div>
          </div>

          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-xl p-12 text-center transition-all ${
              isDragging
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-300 hover:border-blue-400'
            }`}
          >
            <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-700 font-medium mb-2">
              Drop your resume here or click to browse
            </p>
            <p className="text-sm text-gray-500 mb-4">Supports TXT and PDF files</p>
            <input
              type="file"
              accept=".txt,.pdf"
              onChange={handleFileSelect}
              style={{ position: 'absolute', width: 0, height: 0, opacity: 0 }}
              id="file-upload"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer px-4 py-2 bg-gray-200 text-gray-900 rounded-lg hover:bg-gray-300 transition-colors font-medium inline-block"
            >
              Select File
            </label>
          </div>

          <div className="my-6 text-center text-gray-500 text-sm">OR</div>

          <Textarea
            label="Paste Resume Text"
            placeholder="Paste the resume content here..."
            rows={8}
            value={resumeText}
            onChange={(e) => setResumeText(e.target.value)}
          />

          <div className="flex space-x-4 mt-6">
            <Button
              variant="ghost"
              size="lg"
              className="flex-1"
              onClick={() => setStep(1)}
            >
              Back
            </Button>
            <Button
              variant="primary"
              size="lg"
              className="flex-1"
              onClick={() => setStep(3)}
              disabled={!resumeText.trim()}
            >
              Continue to Review
            </Button>
          </div>
        </Card>
      )}

      {step === 3 && (
        <Card className="p-8 animate-slideUp">
          <div className="flex items-center space-x-3 mb-6">
            <div className="bg-blue-50 p-3 rounded-lg">
              <FileText className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Review & Screen</h2>
              <p className="text-sm text-gray-600">Verify details before analysis</p>
            </div>
          </div>

          <div className="space-y-4 mb-6">
            <div className="bg-gray-50 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-2">Job Description</h3>
              <p className="text-sm text-gray-600 line-clamp-3">{jobDescription}</p>
            </div>

            <div className="bg-gray-50 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-2">Resume</h3>
              <p className="text-sm text-gray-600 line-clamp-3">{resumeText}</p>
            </div>
          </div>

          <div className="flex space-x-4">
            <Button
              variant="ghost"
              size="lg"
              className="flex-1"
              onClick={() => setStep(2)}
              disabled={loading}
            >
              Back
            </Button>
            <Button
              variant="primary"
              size="lg"
              className="flex-1"
              onClick={handleScreenResume}
              loading={loading}
              icon={<Sparkles size={20} />}
            >
              {loading ? 'Analyzing with AI...' : 'Start AI Screening'}
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
};

