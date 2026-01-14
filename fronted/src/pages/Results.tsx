import React, { useState } from 'react';
import { CheckCircle, XCircle, TrendingUp, Award, AlertTriangle, ChevronDown, ChevronUp, ArrowLeft, Shield, Zap } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { ScoreCircle } from '../components/ScoreCircle';

interface ResultsData {
  id: string;
  user_id?: string;
  resume_text: string;
  job_description: string;
  overall_score: number;
  shortlist?: boolean;
  skill_match_score?: number;
  experience_score?: number;
  project_score?: number;
  matched_skills: string[];
  missing_skills?: string[];
  ai_explanation?: string;
  reasoning?: string[];
  decision: 'Accept' | 'Reject' | 'Pending' | 'accept' | 'reject' | 'pending';
  bias_detected?: boolean;
  created_at: string;
}

interface ResultsProps {
  data: ResultsData;
  onNavigate: (page: string) => void;
}

export const Results: React.FC<ResultsProps> = ({ data, onNavigate }) => {
  const [showExplanation, setShowExplanation] = useState(false);

  // Handle both old and new data formats - check for valid numbers
  const isValidScore = (score: any): score is number => 
    typeof score === 'number' && !isNaN(score) && isFinite(score);

  const skillMatchScore = isValidScore(data.skill_match_score) 
    ? data.skill_match_score 
    : isValidScore(data.overall_score) 
      ? Math.round(data.overall_score * 0.6) 
      : 0;

  const experienceScore = isValidScore(data.experience_score) 
    ? data.experience_score 
    : isValidScore(data.overall_score) 
      ? Math.round(data.overall_score * 0.4) 
      : 0;

  const projectScore = isValidScore(data.project_score) ? data.project_score : 0;
  const displayScore = isValidScore(data.overall_score) ? data.overall_score : 0;

  // Normalize decision to lowercase for comparison
  const normalizedDecision = data.decision?.toLowerCase() || 'pending';
  const isAccepted = normalizedDecision === 'accept';
  const isShortlisted = data.shortlist === true;

  // Get reasoning array
  const reasoning = data.reasoning || [];
  
  // Bias detection
  const biasDetected = data.bias_detected === true;

  // Show/hide score cards based on available data
  const showSkillCard = isValidScore(data.skill_match_score) || isValidScore(data.overall_score);
  const showExperienceCard = isValidScore(data.experience_score) || isValidScore(data.overall_score);
  const showProjectCard = isValidScore(data.project_score);

  const missingSkills = data.missing_skills || [];
  const aiExplanation = data.ai_explanation || 'No analysis available';

  // Decision badge text
  const decisionText = data.decision ? 
    data.decision.charAt(0).toUpperCase() + data.decision.slice(1).toLowerCase() 
    : 'Pending';

  return (
    <div className="w-full animate-fadeIn">
      <Button
        variant="ghost"
        size="sm"
        onClick={() => onNavigate('dashboard')}
        icon={<ArrowLeft size={18} />}
        className="mb-4"
      >
        Back to Dashboard
      </Button>

      <div className="mb-8">
        <div className="flex items-center space-x-4 mb-4 flex-wrap">
          <h1 className="text-3xl font-bold text-gray-900">Screening Results</h1>
          <Badge
            variant={isAccepted ? 'success' : 'error'}
            size="md"
            icon={
              isAccepted ? (
                <CheckCircle size={16} />
              ) : (
                <XCircle size={16} />
              )
            }
          >
            {decisionText}
          </Badge>
          {isShortlisted && (
            <Badge
              variant="success"
              size="md"
              icon={<Zap size={16} />}
            >
              Shortlisted
            </Badge>
          )}
          {biasDetected && (
            <Badge
              variant="warning"
              size="md"
              icon={<Shield size={16} />}
            >
              Bias Detected
            </Badge>
          )}
        </div>
        <p className="text-gray-600">
          Completed on {new Date(data.created_at).toLocaleString()}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <Card className="lg:col-span-1 p-8 flex items-center justify-center animate-slideUp">
          <ScoreCircle score={displayScore} />
        </Card>

        <div className="lg:col-span-2 grid grid-cols-2 gap-6">
          {showSkillCard && (
            <Card
              className="p-6 animate-slideUp"
              style={{ animationDelay: '100ms' }}
            >
              <div className="flex items-center space-x-3 mb-4">
                <div className="bg-blue-50 p-3 rounded-lg">
                  <TrendingUp className="w-6 h-6 text-blue-600" />
                </div>
                <div>
                  <p className="text-sm text-gray-600">Skill Match</p>
                  <p className="text-3xl font-bold text-gray-900">
                    {skillMatchScore}%
                  </p>
                </div>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all duration-1000"
                  style={{ width: `${skillMatchScore}%` }}
                />
              </div>
            </Card>
          )}

          {showExperienceCard && (
            <Card
              className="p-6 animate-slideUp"
              style={{ animationDelay: '200ms' }}
            >
              <div className="flex items-center space-x-3 mb-4">
                <div className="bg-purple-50 p-3 rounded-lg">
                  <Award className="w-6 h-6 text-purple-600" />
                </div>
                <div>
                  <p className="text-sm text-gray-600">Experience</p>
                  <p className="text-3xl font-bold text-gray-900">
                    {experienceScore}%
                  </p>
                </div>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-purple-600 h-2 rounded-full transition-all duration-1000"
                  style={{ width: `${experienceScore}%` }}
                />
              </div>
            </Card>
          )}

          {showProjectCard && (
            <Card
              className="p-6 animate-slideUp"
              style={{ animationDelay: '250ms' }}
            >
              <div className="flex items-center space-x-3 mb-4">
                <div className="bg-green-50 p-3 rounded-lg">
                  <Zap className="w-6 h-6 text-green-600" />
                </div>
                <div>
                  <p className="text-sm text-gray-600">Project Score</p>
                  <p className="text-3xl font-bold text-gray-900">
                    {projectScore}%
                  </p>
                </div>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-green-600 h-2 rounded-full transition-all duration-1000"
                  style={{ width: `${projectScore}%` }}
                />
              </div>
            </Card>
          )}

          <Card className="col-span-2 p-6 animate-slideUp" style={{ animationDelay: '300ms' }}>
            <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
              <CheckCircle className="w-5 h-5 text-green-600 mr-2" />
              Matched Skills ({data.matched_skills.length})
            </h3>
            <div className="flex flex-wrap gap-2">
              {data.matched_skills.map((skill, index) => (
                <Badge
                  key={index}
                  variant="success"
                  icon={<CheckCircle size={14} />}
                >
                  {skill}
                </Badge>
              ))}
              {data.matched_skills.length === 0 && (
                <p className="text-sm text-gray-500">No matching skills found</p>
              )}
            </div>
          </Card>
        </div>
      </div>

      {reasoning.length > 0 && (
        <Card className="p-6 mb-6 animate-slideUp" style={{ animationDelay: '350ms' }}>
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
            <Zap className="w-5 h-5 text-blue-600 mr-2" />
            AI Reasoning ({reasoning.length})
          </h3>
          <div className="space-y-2">
            {reasoning.map((reason, index) => (
              <div key={index} className="flex items-start space-x-2 text-gray-700">
                <div className="w-2 h-2 bg-blue-500 rounded-full mt-2 flex-shrink-0" />
                <span>{reason}</span>
              </div>
            ))}
          </div>
        </Card>
      )}

      {missingSkills.length > 0 && (
        <Card className="p-6 mb-6 animate-slideUp" style={{ animationDelay: '400ms' }}>
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
            <AlertTriangle className="w-5 h-5 text-red-600 mr-2" />
            Missing Skills ({missingSkills.length})
          </h3>
          <div className="flex flex-wrap gap-2">
            {missingSkills.map((skill, index) => (
              <Badge
                key={index}
                variant="error"
                icon={<XCircle size={14} />}
              >
                {skill}
              </Badge>
            ))}
          </div>
        </Card>
      )}

      <Card className="p-6 animate-slideUp" style={{ animationDelay: '500ms' }}>
        <button
          onClick={() => setShowExplanation(!showExplanation)}
          className="w-full flex items-center justify-between text-left"
        >
          <h3 className="font-semibold text-gray-900 flex items-center">
            <div className="bg-gradient-to-br from-blue-600 to-blue-700 p-2 rounded-lg mr-3">
              <Award className="w-5 h-5 text-white" />
            </div>
            AI Detailed Analysis
          </h3>
          {showExplanation ? (
            <ChevronUp className="w-5 h-5 text-gray-400" />
          ) : (
            <ChevronDown className="w-5 h-5 text-gray-400" />
          )}
        </button>

        {showExplanation && (
          <div className="mt-4 pt-4 border-t border-gray-200 animate-slideDown">
            <p className="text-gray-700 leading-relaxed">{aiExplanation}</p>
          </div>
        )}
      </Card>

      <div className="mt-8 flex justify-center space-x-4">
        <Button
          variant="secondary"
          size="lg"
          onClick={() => onNavigate('history')}
        >
          View All History
        </Button>
        <Button
          variant="primary"
          size="lg"
          onClick={() => onNavigate('screen')}
        >
          Screen Another Resume
        </Button>
      </div>
    </div>
  );
};

