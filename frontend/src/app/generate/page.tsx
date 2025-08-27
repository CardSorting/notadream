'use client';

import React, { useState } from 'react';
import { apiService, ReplicateRequest } from '@/lib/api';
import Navbar from '@/components/Navbar';
import { useAuth } from '@/contexts/AuthContext';

const GeneratePage: React.FC = () => {
  const { user, profile, refreshProfile } = useAuth();
  const [prompt, setPrompt] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<ReplicateRequest | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiService.createRequest({
        prompt: prompt.trim(),
        model_name: 'google/nano-banana',
        image_urls: [],
        credit_cost: 25
      });
      
      setResult(response.data);
      await refreshProfile(); // Refresh to update credit balance
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to create request');
    } finally {
      setIsLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto py-20 px-4">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-gray-900 mb-4">Please Sign In</h1>
            <p className="text-gray-600 mb-8">You need to be signed in to generate images.</p>
            <a
              href="/login"
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium"
            >
              Sign In
            </a>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-4xl mx-auto py-8 px-4">
        <div className="bg-white rounded-lg shadow-sm border p-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-6">Generate Image</h1>
          
          <div className="mb-6">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center space-x-2">
                <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <span className="text-blue-800 font-medium">
                  Your Credits: {profile?.credit_balance || 0} 
                  <span className="text-blue-600 ml-2">(Cost: 25 credits per image)</span>
                </span>
              </div>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="prompt" className="block text-sm font-medium text-gray-700 mb-2">
                Describe your image
              </label>
              <textarea
                id="prompt"
                rows={4}
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500"
                placeholder="A majestic mountain landscape at sunset with golden light..."
                required
              />
            </div>

            <button
              type="submit"
              disabled={isLoading || !prompt.trim() || (profile?.credit_balance || 0) < 25}
              className={`w-full px-4 py-3 rounded-lg font-medium ${
                isLoading || !prompt.trim() || (profile?.credit_balance || 0) < 25
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-blue-600 hover:bg-blue-700 text-white'
              }`}
            >
              {isLoading ? (
                <div className="flex items-center justify-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Generating...</span>
                </div>
              ) : (profile?.credit_balance || 0) < 25 ? (
                'Insufficient Credits'
              ) : (
                'Generate Image'
              )}
            </button>
          </form>

          {error && (
            <div className="mt-6 bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-center space-x-2">
                <svg className="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <span className="text-red-800">{error}</span>
              </div>
            </div>
          )}

          {result && (
            <div className="mt-8 border-t pt-8">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Generation Status</h2>
              <div className="bg-gray-50 rounded-lg p-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <span className="text-sm font-medium text-gray-500">Request ID:</span>
                    <p className="text-sm text-gray-900 font-mono">{result.id}</p>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-500">Status:</span>
                    <span className={`ml-2 inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      result.status === 'completed' 
                        ? 'bg-green-100 text-green-800'
                        : result.status === 'failed' || result.status === 'insufficient_credits'
                        ? 'bg-red-100 text-red-800'
                        : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {result.status.replace('_', ' ').toUpperCase()}
                    </span>
                  </div>
                  <div className="md:col-span-2">
                    <span className="text-sm font-medium text-gray-500">Prompt:</span>
                    <p className="text-sm text-gray-900 mt-1">{result.prompt}</p>
                  </div>
                </div>

                {result.result_url && (
                  <div className="mt-6">
                    <h3 className="text-lg font-medium text-gray-900 mb-2">Generated Image</h3>
                    <img 
                      src={result.result_url} 
                      alt="Generated image"
                      className="max-w-full h-auto rounded-lg border"
                    />
                  </div>
                )}

                {result.error_message && (
                  <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-3">
                    <span className="text-red-800">{result.error_message}</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default GeneratePage;