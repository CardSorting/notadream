'use client';

import React from 'react';
import Navbar from '@/components/Navbar';

interface MockupTemplate {
  id: string;
  name: string;
  category: 'apparel' | 'accessories';
  template_type: string;
  color?: string;
  size?: string;
  credit_cost: number;
  preview_image?: string;
  description: string;
}

interface MockupCategoriesViewProps {
  isAuthenticated: boolean;
  isLoading: boolean;
  templates: MockupTemplate[];
  searchQuery: string;
  searchResults: MockupTemplate[];
  showSearchResults: boolean;
  apparelCount: number;
  accessoriesCount: number;
  userBalance: number;
  onSearchInputChange: (value: string) => void;
  onTemplateClick: (template: MockupTemplate) => void;
  onCategoryClick: (category: 'apparel' | 'accessories') => void;
}

const MockupCategoriesView: React.FC<MockupCategoriesViewProps> = ({
  isAuthenticated,
  isLoading,
  templates,
  searchQuery,
  searchResults,
  showSearchResults,
  apparelCount,
  accessoriesCount,
  userBalance,
  onSearchInputChange,
  onTemplateClick,
  onCategoryClick
}) => {
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto py-20 px-4">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-gray-900 mb-4">Please Sign In</h1>
            <p className="text-gray-600 mb-8">You need to be signed in to create mockups.</p>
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
    <div className="bg-white min-h-screen">
      <Navbar />
      
      {/* Hero Section */}
      <div className="bg-gray-50 border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Mockup Studio</h1>
            <p className="text-gray-600 mb-4">Create professional product mockups with our template library</p>
            <div className="flex items-center justify-center space-x-1 text-sm">
              <span className="text-gray-500">Credits:</span>
              <span className="font-medium text-yellow-600">{userBalance}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Search Bar */}
        <div className="max-w-2xl mx-auto mb-8 relative">
          <div className="relative">
            <input
              type="text"
              placeholder="Search mockup templates..."
              value={searchQuery}
              onChange={(e) => onSearchInputChange(e.target.value)}
              className="w-full px-4 py-3 pl-12 border border-gray-300 rounded-md focus:outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-200"
            />
            <svg 
              className="w-5 h-5 text-gray-400 absolute left-4 top-1/2 transform -translate-y-1/2" 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>

          {/* Search Results Dropdown */}
          {showSearchResults && (
            <div className="absolute top-full mt-1 w-full bg-white border border-gray-200 rounded-md shadow-lg z-10 max-h-96 overflow-y-auto">
              {searchResults.length > 0 ? (
                <>
                  <div className="px-4 py-2 text-sm text-gray-500 border-b bg-gray-50">
                    {searchResults.length} result{searchResults.length !== 1 ? 's' : ''} found
                  </div>
                  {searchResults.map((template) => (
                    <div
                      key={template.id}
                      onClick={() => onTemplateClick(template)}
                      className="px-4 py-3 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-b-0 transition-colors"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <h4 className="font-medium text-gray-900 text-sm">{template.name}</h4>
                          <div className="flex items-center mt-1 text-xs text-gray-500">
                            <span className="px-2 py-0.5 bg-gray-100 rounded-full capitalize">
                              {template.category}
                            </span>
                            <span className="ml-2">{template.template_type.replace('_', ' ')}</span>
                            <span className="ml-2 font-medium text-orange-600">{template.credit_cost} credits</span>
                          </div>
                        </div>
                        <svg className="w-4 h-4 text-gray-400 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                  ))}
                </>
              ) : (
                <div className="px-4 py-8 text-center text-gray-500 text-sm">
                  No templates found for "{searchQuery}"
                </div>
              )}
            </div>
          )}
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="text-center py-16">
            <div className="relative">
              <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-gray-200 border-t-orange-500"></div>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-6 h-6 bg-orange-100 rounded-full animate-pulse"></div>
              </div>
            </div>
            <div className="mt-6 space-y-2">
              <p className="text-lg font-medium text-gray-900">
                {templates.length === 0 ? 'Loading Mockup Studio' : 'Loading Templates'}
              </p>
              <p className="text-sm text-gray-500 max-w-sm mx-auto">
                {templates.length === 0 
                  ? 'Setting up your workspace...' 
                  : 'Fetching the latest mockup templates for you...'
                }
              </p>
            </div>
          </div>
        )}

        {/* Categories Section */}
        {!isLoading ? (
          <>
            <div className="mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Browse Categories</h2>
              <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
                {/* Apparel Category Card */}
                <div 
                  onClick={() => onCategoryClick('apparel')}
                  className="bg-white border border-gray-200 rounded-lg hover:shadow-md transition-all duration-300 cursor-pointer group overflow-hidden"
                >
                  <div className="aspect-[4/3] bg-gradient-to-br from-blue-50 to-blue-100 flex items-center justify-center relative">
                    <div className="text-5xl group-hover:scale-105 transition-transform duration-300">
                      👕
                    </div>
                    <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-5 transition-all duration-300" />
                  </div>
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-lg font-bold text-gray-900">Apparel</h3>
                      <svg className="w-4 h-4 text-gray-400 group-hover:text-orange-500 group-hover:translate-x-0.5 transition-all" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                    <p className="text-sm text-gray-600 mb-3">T-shirts, hoodies, tank tops and more clothing mockups</p>
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-500">{apparelCount} templates</span>
                      <div className="text-xs text-orange-600 font-medium">
                        Explore collection
                      </div>
                    </div>
                  </div>
                </div>

                {/* Accessories Category Card */}
                <div 
                  onClick={() => onCategoryClick('accessories')}
                  className="bg-white border border-gray-200 rounded-lg hover:shadow-md transition-all duration-300 cursor-pointer group overflow-hidden"
                >
                  <div className="aspect-[4/3] bg-gradient-to-br from-purple-50 to-purple-100 flex items-center justify-center relative">
                    <div className="text-5xl group-hover:scale-105 transition-transform duration-300">
                      🎒
                    </div>
                    <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-5 transition-all duration-300" />
                  </div>
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-lg font-bold text-gray-900">Accessories</h3>
                      <svg className="w-4 h-4 text-gray-400 group-hover:text-orange-500 group-hover:translate-x-0.5 transition-all" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                    <p className="text-sm text-gray-600 mb-3">Bags, phone cases, mugs and other accessory mockups</p>
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-500">{accessoriesCount} templates</span>
                      <div className="text-xs text-orange-600 font-medium">
                        Explore collection
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Quick Stats */}
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 max-w-4xl mx-auto">
              <div className="flex items-center justify-center space-x-8 text-center">
                <div>
                  <div className="text-2xl font-bold text-gray-900">{templates.length}</div>
                  <div className="text-xs text-gray-500">Total Templates</div>
                </div>
                <div className="w-px h-8 bg-gray-300"></div>
                <div>
                  <div className="text-2xl font-bold text-gray-900">{userBalance}</div>
                  <div className="text-xs text-gray-500">Your Credits</div>
                </div>
                <div className="w-px h-8 bg-gray-300"></div>
                <div>
                  <div className="text-2xl font-bold text-gray-900">2</div>
                  <div className="text-xs text-gray-500">Categories</div>
                </div>
              </div>
            </div>
          </>
        ) : (
          /* Skeleton Loading State */
          <div className="animate-pulse">
            <div className="mb-6">
              <div className="h-6 bg-gray-200 rounded w-48 mb-4"></div>
              <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
                {/* Skeleton Category Cards */}
                {[1, 2].map((item) => (
                  <div key={item} className="bg-white border border-gray-200 rounded-lg overflow-hidden">
                    <div className="aspect-[4/3] bg-gray-200"></div>
                    <div className="p-4">
                      <div className="h-5 bg-gray-200 rounded w-20 mb-2"></div>
                      <div className="h-4 bg-gray-200 rounded w-full mb-3"></div>
                      <div className="flex items-center justify-between">
                        <div className="h-3 bg-gray-200 rounded w-24"></div>
                        <div className="h-3 bg-gray-200 rounded w-32"></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Skeleton Stats */}
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 max-w-4xl mx-auto">
              <div className="flex items-center justify-center space-x-8 text-center">
                <div>
                  <div className="h-8 bg-gray-200 rounded w-12 mb-1"></div>
                  <div className="h-3 bg-gray-200 rounded w-20"></div>
                </div>
                <div className="w-px h-8 bg-gray-300"></div>
                <div>
                  <div className="h-8 bg-gray-200 rounded w-12 mb-1"></div>
                  <div className="h-3 bg-gray-200 rounded w-16"></div>
                </div>
                <div className="w-px h-8 bg-gray-300"></div>
                <div>
                  <div className="h-8 bg-gray-200 rounded w-8 mb-1"></div>
                  <div className="h-3 bg-gray-200 rounded w-16"></div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MockupCategoriesView;