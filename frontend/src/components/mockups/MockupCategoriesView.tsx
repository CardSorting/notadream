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
      <div className="bg-gradient-to-br from-gray-50 to-gray-100 border-b">
        <div className="max-w-6xl mx-auto px-6 py-12">
          <div className="text-center space-y-4">
            <h1 className="text-4xl lg:text-5xl font-bold text-gray-900">Mockup Studio</h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto leading-relaxed">
              Create professional product mockups with our curated template library
            </p>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6">
        {/* Search Section */}
        <div className="py-12">
          <div className="text-center mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">Find Your Perfect Template</h2>
            <p className="text-gray-600">Search through our collection or browse by category</p>
          </div>
          
          <div className="max-w-xl mx-auto relative">
            <div className="relative">
              <input
                type="text"
                placeholder="Search mockup templates..."
                value={searchQuery}
                onChange={(e) => onSearchInputChange(e.target.value)}
                className="w-full px-6 py-4 pl-14 text-lg border-2 border-gray-200 rounded-xl focus:outline-none focus:border-orange-400 focus:ring-4 focus:ring-orange-100 transition-all"
              />
              <svg 
                className="w-6 h-6 text-gray-400 absolute left-4 top-1/2 transform -translate-y-1/2" 
                fill="none" 
                stroke="currentColor" 
                viewBox="0 0 24 24"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>

            {/* Search Results Dropdown */}
            {showSearchResults && (
              <div className="absolute top-full mt-2 w-full bg-white border-2 border-gray-100 rounded-xl shadow-xl z-10 max-h-96 overflow-hidden">
                {searchResults.length > 0 ? (
                  <>
                    <div className="px-6 py-3 text-sm font-medium text-gray-700 border-b bg-gray-50">
                      {searchResults.length} result{searchResults.length !== 1 ? 's' : ''} found
                    </div>
                    <div className="max-h-80 overflow-y-auto">
                      {searchResults.map((template) => (
                        <div
                          key={template.id}
                          onClick={() => onTemplateClick(template)}
                          className="px-6 py-4 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-b-0 transition-colors"
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex-1">
                              <h4 className="font-semibold text-gray-900">{template.name}</h4>
                              <div className="flex items-center mt-2 gap-3">
                                <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full capitalize font-medium">
                                  {template.category}
                                </span>
                                <span className="text-sm text-gray-500">{template.template_type.replace('_', ' ')}</span>
                                <span className="text-sm font-semibold text-orange-600">{template.credit_cost} credits</span>
                              </div>
                            </div>
                            <svg className="w-5 h-5 text-gray-400 ml-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </div>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="px-6 py-12 text-center text-gray-500">
                    <svg className="w-12 h-12 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 12h6m-6-4h6m2 5.291A7.962 7.962 0 0112 15c-2.34 0-4.29-1.009-5.824-2.562M15 6.306a7.962 7.962 0 00-5.824-2.562 7.962 7.962 0 00-5.824 2.562M12 3v3" />
                    </svg>
                    <p className="font-medium">No templates found for "{searchQuery}"</p>
                    <p className="text-sm mt-1">Try a different search term</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="text-center py-20">
            <div className="relative mb-8">
              <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-gray-200 border-t-orange-500"></div>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-8 h-8 bg-orange-100 rounded-full animate-pulse"></div>
              </div>
            </div>
            <div className="space-y-3">
              <h3 className="text-2xl font-semibold text-gray-900">
                {templates.length === 0 ? 'Setting Up Mockup Studio' : 'Loading Templates'}
              </h3>
              <p className="text-gray-600 max-w-md mx-auto">
                {templates.length === 0 
                  ? 'Preparing your creative workspace with the latest templates...' 
                  : 'Fetching the newest mockup templates for your projects...'
                }
              </p>
            </div>
          </div>
        )}

        {/* Categories Section */}
        {!isLoading ? (
          <div className="pb-12">
            <div className="text-center mb-12">
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">Browse Categories</h2>
              <p className="text-gray-600">Choose from our organized template collections</p>
            </div>
            
            <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto mb-12">
              {/* Apparel Category Card */}
              <div 
                onClick={() => onCategoryClick('apparel')}
                className="group cursor-pointer"
              >
                <div className="bg-white border-2 border-gray-100 rounded-2xl overflow-hidden hover:border-orange-200 hover:shadow-xl transition-all duration-300">
                  <div className="aspect-[5/3] bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center relative overflow-hidden">
                    <div className="text-7xl group-hover:scale-110 transition-transform duration-500">
                      👕
                    </div>
                    <div className="absolute inset-0 bg-gradient-to-t from-black/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                  </div>
                  <div className="p-8">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-2xl font-bold text-gray-900">Apparel</h3>
                      <div className="p-2 rounded-full bg-gray-100 group-hover:bg-orange-100 transition-colors">
                        <svg className="w-6 h-6 text-gray-600 group-hover:text-orange-600 group-hover:translate-x-1 transition-all" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                    <p className="text-gray-600 mb-6 leading-relaxed">T-shirts, hoodies, tank tops and more clothing mockups for your designs</p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="text-2xl font-bold text-gray-900">{apparelCount}</span>
                        <span className="text-gray-500">templates</span>
                      </div>
                      <div className="text-orange-600 font-semibold group-hover:text-orange-700">
                        Explore Collection →
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Accessories Category Card */}
              <div 
                onClick={() => onCategoryClick('accessories')}
                className="group cursor-pointer"
              >
                <div className="bg-white border-2 border-gray-100 rounded-2xl overflow-hidden hover:border-orange-200 hover:shadow-xl transition-all duration-300">
                  <div className="aspect-[5/3] bg-gradient-to-br from-purple-50 to-pink-100 flex items-center justify-center relative overflow-hidden">
                    <div className="text-7xl group-hover:scale-110 transition-transform duration-500">
                      🎒
                    </div>
                    <div className="absolute inset-0 bg-gradient-to-t from-black/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                  </div>
                  <div className="p-8">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-2xl font-bold text-gray-900">Accessories</h3>
                      <div className="p-2 rounded-full bg-gray-100 group-hover:bg-orange-100 transition-colors">
                        <svg className="w-6 h-6 text-gray-600 group-hover:text-orange-600 group-hover:translate-x-1 transition-all" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                    <p className="text-gray-600 mb-6 leading-relaxed">Bags, phone cases, mugs and other accessory mockups for your brand</p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="text-2xl font-bold text-gray-900">{accessoriesCount}</span>
                        <span className="text-gray-500">templates</span>
                      </div>
                      <div className="text-orange-600 font-semibold group-hover:text-orange-700">
                        Explore Collection →
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Stats Overview */}
            <div className="bg-gradient-to-r from-gray-50 to-gray-100 rounded-2xl p-8 max-w-2xl mx-auto">
              <div className="flex items-center justify-center divide-x divide-gray-300">
                <div className="px-8 text-center">
                  <div className="text-3xl font-bold text-gray-900 mb-2">{templates.length}</div>
                  <div className="text-gray-600 font-medium">Total Templates</div>
                </div>
                <div className="px-8 text-center">
                  <div className="text-3xl font-bold text-gray-900 mb-2">2</div>
                  <div className="text-gray-600 font-medium">Categories</div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Skeleton Loading State */
          <div className="animate-pulse pb-12">
            <div className="text-center mb-12">
              <div className="h-8 bg-gray-200 rounded-lg w-64 mx-auto mb-3"></div>
              <div className="h-5 bg-gray-200 rounded w-96 mx-auto"></div>
            </div>
            
            <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto mb-12">
              {[1, 2].map((item) => (
                <div key={item} className="bg-white border-2 border-gray-100 rounded-2xl overflow-hidden">
                  <div className="aspect-[5/3] bg-gray-200"></div>
                  <div className="p-8">
                    <div className="h-8 bg-gray-200 rounded w-24 mb-4"></div>
                    <div className="h-5 bg-gray-200 rounded w-full mb-6"></div>
                    <div className="flex items-center justify-between">
                      <div className="h-6 bg-gray-200 rounded w-20"></div>
                      <div className="h-5 bg-gray-200 rounded w-32"></div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="bg-gray-100 rounded-2xl p-8 max-w-2xl mx-auto">
              <div className="flex items-center justify-center divide-x divide-gray-300">
                <div className="px-8 text-center">
                  <div className="h-10 bg-gray-200 rounded w-16 mx-auto mb-2"></div>
                  <div className="h-4 bg-gray-200 rounded w-24 mx-auto"></div>
                </div>
                <div className="px-8 text-center">
                  <div className="h-10 bg-gray-200 rounded w-12 mx-auto mb-2"></div>
                  <div className="h-4 bg-gray-200 rounded w-20 mx-auto"></div>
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