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
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-blue-50/30">
        <Navbar />
        <div className="max-w-3xl mx-auto py-24 lg:py-32 px-6">
          <div className="text-center">
            <div className="w-20 h-20 bg-gradient-to-r from-orange-100 to-pink-100 rounded-3xl flex items-center justify-center mx-auto mb-8">
              <svg className="w-10 h-10 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <h1 className="text-4xl lg:text-5xl font-black text-slate-900 mb-4 tracking-tight">Welcome to Mockup Studio</h1>
            <p className="text-xl text-slate-600 mb-8 font-light leading-relaxed">Sign in to access our premium template library and create professional mockups</p>
            <a
              href="/login"
              className="inline-flex items-center gap-2 bg-gradient-to-r from-orange-500 to-pink-500 hover:from-orange-600 hover:to-pink-600 text-white px-8 py-4 rounded-2xl font-semibold text-lg transition-all duration-300 transform hover:-translate-y-0.5 hover:shadow-lg"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1" />
              </svg>
              Sign In to Continue
            </a>
            <div className="flex items-center justify-center gap-6 pt-8 text-sm text-slate-500">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <span>Free Account</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                <span>Instant Access</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white min-h-screen relative">
      <div className="absolute inset-0 pointer-events-none" style={{zIndex: -1}}>
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_80%,_rgba(120,119,198,0.03)_0%,_transparent_50%)]"></div>
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_20%,_rgba(251,146,60,0.03)_0%,_transparent_50%)]"></div>
        <div className="absolute inset-0 bg-[conic-gradient(from_0deg_at_50%_100%,_transparent_0deg,_rgba(236,72,153,0.02)_180deg,_transparent_360deg)]"></div>
      </div>
      <div className="relative z-10">
        <Navbar />
      
      {/* Hero Section */}
      <div className="relative bg-gradient-to-br from-slate-50/80 via-white/95 to-blue-50/40 border-b border-slate-200/60 backdrop-blur-sm">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_40%,_rgba(255,255,255,0.8)_0%,_transparent_70%)] pointer-events-none -z-10"></div>
        <div className="relative z-10 max-w-7xl mx-auto px-6 py-16 lg:py-20">
          <div className="text-center space-y-6">
            <div className="space-y-2">
              <h1 className="relative z-20 text-5xl lg:text-6xl xl:text-7xl font-black bg-gradient-to-r from-slate-900 via-slate-800 to-slate-600 bg-clip-text text-transparent leading-tight tracking-tight">
                Mockup Studio
              </h1>
              <div className="relative z-20 w-24 h-1 bg-gradient-to-r from-orange-500 to-pink-500 mx-auto rounded-full"></div>
            </div>
            <p className="relative z-20 text-xl lg:text-2xl text-slate-600 max-w-3xl mx-auto leading-relaxed font-light">
              Create stunning product mockups with our professionally curated template library
            </p>
            <div className="relative z-20 flex items-center justify-center gap-8 pt-4 text-sm text-slate-500">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="font-medium">Live Templates</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                <span className="font-medium">Professional Quality</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="relative max-w-6xl mx-auto px-6">
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-slate-50/20 to-transparent pointer-events-none rounded-3xl"></div>
        {/* Search Section */}
        <div className="relative py-16 lg:py-20">
          <div className="text-center mb-12">
            <div className="space-y-3">
              <h2 className="text-3xl lg:text-4xl font-bold text-slate-900 tracking-tight">Find Your Perfect Template</h2>
              <p className="text-lg text-slate-600 font-light">Search through our collection or browse by category</p>
            </div>
          </div>
          
          <div className="max-w-2xl mx-auto relative">
            <div className="relative group">
              <div className="absolute inset-0 bg-gradient-to-r from-orange-500/10 to-pink-500/10 rounded-2xl blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10"></div>
              <input
                type="text"
                placeholder="Search mockup templates..."
                value={searchQuery}
                onChange={(e) => onSearchInputChange(e.target.value)}
                className="relative w-full px-6 py-5 pl-14 text-lg bg-white/95 backdrop-blur-sm border border-slate-200/60 rounded-2xl focus:outline-none focus:border-orange-400 focus:ring-4 focus:ring-orange-100/50 transition-all duration-300 shadow-lg shadow-slate-900/10 hover:shadow-xl hover:shadow-slate-900/15 focus:shadow-2xl focus:shadow-orange-500/20 group-hover:border-slate-300/80"
              />
              <svg 
                className="w-6 h-6 text-slate-400 absolute left-5 top-1/2 transform -translate-y-1/2 transition-colors group-hover:text-slate-500 z-10" 
                fill="none" 
                stroke="currentColor" 
                viewBox="0 0 24 24"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>

            {/* Search Results Dropdown */}
            {showSearchResults && (
              <div className="absolute top-full mt-3 w-full bg-white/95 backdrop-blur-md border border-slate-200/50 rounded-2xl shadow-2xl shadow-slate-900/25 z-50 max-h-96 overflow-hidden ring-1 ring-black/5">
                <div className="absolute inset-0 bg-gradient-to-b from-white/50 to-transparent pointer-events-none rounded-2xl"></div>
                {searchResults.length > 0 ? (
                  <>
                    <div className="px-6 py-4 text-sm font-medium text-slate-700 border-b border-slate-100 bg-slate-50/50">
                      <div className="flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        <span>{searchResults.length} result{searchResults.length !== 1 ? 's' : ''} found</span>
                      </div>
                    </div>
                    <div className="max-h-80 overflow-y-auto">
                      {searchResults.map((template) => (
                        <div
                          key={template.id}
                          onClick={() => onTemplateClick(template)}
                          className="px-6 py-5 hover:bg-slate-50 cursor-pointer border-b border-slate-100 last:border-b-0 transition-all duration-200 group"
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex-1">
                              <h4 className="font-semibold text-slate-900 group-hover:text-slate-800">{template.name}</h4>
                              <div className="flex items-center mt-3 gap-3 flex-wrap">
                                <span className="px-3 py-1.5 bg-slate-100 text-slate-700 text-sm rounded-full capitalize font-medium group-hover:bg-slate-200 transition-colors">
                                  {template.category}
                                </span>
                                <span className="text-sm text-slate-500 font-medium">{template.template_type.replace('_', ' ')}</span>
                                <div className="flex items-center gap-1">
                                  <div className="w-1.5 h-1.5 bg-orange-400 rounded-full"></div>
                                  <span className="text-sm font-semibold text-orange-600">{template.credit_cost} credits</span>
                                </div>
                              </div>
                            </div>
                            <svg className="w-5 h-5 text-slate-400 ml-4 group-hover:text-slate-600 group-hover:translate-x-0.5 transition-all" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </div>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="px-6 py-16 text-center text-slate-500">
                    <div className="w-16 h-16 bg-slate-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                      <svg className="w-8 h-8 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                      </svg>
                    </div>
                    <h4 className="font-semibold text-slate-900 mb-1">No templates found</h4>
                    <p className="text-sm">Try searching for "{searchQuery.split(' ')[0]}" or browse our categories</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="text-center py-24 lg:py-32">
            <div className="relative mb-10">
              <div className="inline-block animate-spin rounded-full h-20 w-20 border-4 border-slate-200 border-t-orange-500 drop-shadow-sm"></div>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-10 h-10 bg-gradient-to-r from-orange-100 to-pink-100 rounded-full animate-pulse"></div>
              </div>
            </div>
            <div className="space-y-4 max-w-lg mx-auto">
              <h3 className="text-3xl font-bold text-slate-900 tracking-tight">
                {templates.length === 0 ? 'Setting Up Your Studio' : 'Loading Templates'}
              </h3>
              <p className="text-lg text-slate-600 font-light leading-relaxed">
                {templates.length === 0 
                  ? 'Preparing your creative workspace with professionally curated templates...' 
                  : 'Fetching the newest mockup templates for your next project...'
                }
              </p>
              <div className="flex items-center justify-center gap-2 pt-2">
                <div className="w-2 h-2 bg-orange-400 rounded-full animate-pulse"></div>
                <div className="w-2 h-2 bg-pink-400 rounded-full animate-pulse" style={{animationDelay: '0.2s'}}></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse" style={{animationDelay: '0.4s'}}></div>
              </div>
            </div>
          </div>
        )}

        {/* Categories Section */}
        {!isLoading ? (
          <div className="pb-20">
            <div className="text-center mb-16">
              <div className="space-y-4">
                <h2 className="text-3xl lg:text-4xl font-bold text-slate-900 tracking-tight">Browse Collections</h2>
                <p className="text-lg text-slate-600 font-light">Explore our professionally organized template libraries</p>
              </div>
            </div>
            
            <div className="grid md:grid-cols-2 gap-10 max-w-5xl mx-auto mb-16">
              {/* Apparel Category Card */}
              <div 
                onClick={() => onCategoryClick('apparel')}
                className="group cursor-pointer"
              >
                <div className="relative bg-white border border-slate-200/60 rounded-3xl overflow-hidden hover:border-orange-300/80 transition-all duration-500 transform hover:-translate-y-2 shadow-lg shadow-slate-900/10 hover:shadow-2xl hover:shadow-slate-900/20">
                  <div className="absolute inset-0 bg-gradient-to-br from-white/80 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none z-10"></div>
                  <div className="aspect-[5/3] bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 flex items-center justify-center relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-blue-100/50 to-purple-100/50 opacity-60"></div>
                    <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_20%,_rgba(255,255,255,0.3)_0%,_transparent_50%)]"></div>
                    <div className="relative text-8xl group-hover:scale-110 transition-transform duration-700 drop-shadow-lg z-20">
                      👕
                    </div>
                    <div className="absolute inset-0 bg-gradient-to-t from-black/10 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 z-10" />
                    <div className="absolute top-4 right-4 px-3 py-1.5 bg-white/95 backdrop-blur-md rounded-full text-sm font-semibold text-slate-700 opacity-0 group-hover:opacity-100 transition-all duration-300 shadow-lg shadow-slate-900/20 z-30">
                      {apparelCount} templates
                    </div>
                  </div>
                  <div className="p-8 lg:p-10">
                    <div className="flex items-center justify-between mb-5">
                      <h3 className="text-2xl lg:text-3xl font-bold text-slate-900 tracking-tight">Apparel</h3>
                      <div className="p-3 rounded-2xl bg-slate-100 group-hover:bg-orange-100 transition-all duration-300">
                        <svg className="w-6 h-6 text-slate-600 group-hover:text-orange-600 group-hover:translate-x-1 transition-all duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                    <p className="text-slate-600 mb-8 leading-relaxed font-light text-lg">T-shirts, hoodies, tank tops and premium clothing mockups for your brand designs</p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="flex items-center gap-2">
                          <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                          <span className="text-xl font-bold text-slate-900">{apparelCount}</span>
                        </div>
                        <span className="text-slate-500 font-medium">templates</span>
                      </div>
                      <div className="flex items-center gap-2 text-orange-600 font-semibold group-hover:text-orange-700 transition-colors">
                        <span>Explore Collection</span>
                        <svg className="w-4 h-4 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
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
                <div className="relative bg-white border border-slate-200/60 rounded-3xl overflow-hidden hover:border-orange-300/80 transition-all duration-500 transform hover:-translate-y-2 shadow-lg shadow-slate-900/10 hover:shadow-2xl hover:shadow-slate-900/20">
                  <div className="absolute inset-0 bg-gradient-to-br from-white/80 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none z-10"></div>
                  <div className="aspect-[5/3] bg-gradient-to-br from-purple-50 via-pink-50 to-rose-50 flex items-center justify-center relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-purple-100/50 to-rose-100/50 opacity-60"></div>
                    <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_30%,_rgba(255,255,255,0.3)_0%,_transparent_50%)]"></div>
                    <div className="relative text-8xl group-hover:scale-110 transition-transform duration-700 drop-shadow-lg z-20">
                      🎒
                    </div>
                    <div className="absolute inset-0 bg-gradient-to-t from-black/10 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 z-10" />
                    <div className="absolute top-4 right-4 px-3 py-1.5 bg-white/95 backdrop-blur-md rounded-full text-sm font-semibold text-slate-700 opacity-0 group-hover:opacity-100 transition-all duration-300 shadow-lg shadow-slate-900/20 z-30">
                      {accessoriesCount} templates
                    </div>
                  </div>
                  <div className="p-8 lg:p-10">
                    <div className="flex items-center justify-between mb-5">
                      <h3 className="text-2xl lg:text-3xl font-bold text-slate-900 tracking-tight">Accessories</h3>
                      <div className="p-3 rounded-2xl bg-slate-100 group-hover:bg-orange-100 transition-all duration-300">
                        <svg className="w-6 h-6 text-slate-600 group-hover:text-orange-600 group-hover:translate-x-1 transition-all duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                    <p className="text-slate-600 mb-8 leading-relaxed font-light text-lg">Bags, phone cases, mugs and premium accessory mockups for your brand identity</p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="flex items-center gap-2">
                          <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                          <span className="text-xl font-bold text-slate-900">{accessoriesCount}</span>
                        </div>
                        <span className="text-slate-500 font-medium">templates</span>
                      </div>
                      <div className="flex items-center gap-2 text-orange-600 font-semibold group-hover:text-orange-700 transition-colors">
                        <span>Explore Collection</span>
                        <svg className="w-4 h-4 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Stats Overview */}
            <div className="relative bg-gradient-to-r from-slate-50/80 via-white to-slate-50/80 backdrop-blur-sm border border-slate-200/60 rounded-3xl p-10 max-w-3xl mx-auto shadow-xl shadow-slate-900/10">
              <div className="absolute inset-0 bg-gradient-to-br from-white/60 via-transparent to-slate-50/30 rounded-3xl pointer-events-none"></div>
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,_rgba(255,255,255,0.4)_0%,_transparent_70%)] pointer-events-none"></div>
              <div className="relative flex items-center justify-center divide-x divide-slate-200/80">
                <div className="px-10 text-center">
                  <div className="text-4xl lg:text-5xl font-black text-slate-900 mb-3 bg-gradient-to-r from-slate-900 to-slate-700 bg-clip-text text-transparent drop-shadow-sm">
                    {templates.length}
                  </div>
                  <div className="text-slate-600 font-medium text-lg">Premium Templates</div>
                  <div className="w-12 h-0.5 bg-gradient-to-r from-orange-400 to-pink-400 mx-auto mt-2 rounded-full shadow-sm"></div>
                </div>
                <div className="px-10 text-center">
                  <div className="text-4xl lg:text-5xl font-black text-slate-900 mb-3 bg-gradient-to-r from-slate-900 to-slate-700 bg-clip-text text-transparent drop-shadow-sm">
                    2
                  </div>
                  <div className="text-slate-600 font-medium text-lg">Curated Collections</div>
                  <div className="w-12 h-0.5 bg-gradient-to-r from-blue-400 to-purple-400 mx-auto mt-2 rounded-full shadow-sm"></div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Skeleton Loading State */
          <div className="animate-pulse pb-20">
            <div className="text-center mb-16">
              <div className="h-10 bg-slate-200 rounded-2xl w-80 mx-auto mb-4"></div>
              <div className="h-6 bg-slate-100 rounded-xl w-96 mx-auto"></div>
            </div>
            
            <div className="grid md:grid-cols-2 gap-10 max-w-5xl mx-auto mb-16">
              {[1, 2].map((item) => (
                <div key={item} className="bg-white border border-slate-200 rounded-3xl overflow-hidden">
                  <div className="aspect-[5/3] bg-gradient-to-br from-slate-100 to-slate-200"></div>
                  <div className="p-8 lg:p-10">
                    <div className="h-9 bg-slate-200 rounded-xl w-32 mb-5"></div>
                    <div className="h-6 bg-slate-100 rounded-lg w-full mb-8"></div>
                    <div className="flex items-center justify-between">
                      <div className="h-7 bg-slate-200 rounded-lg w-24"></div>
                      <div className="h-6 bg-slate-100 rounded-lg w-36"></div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="bg-gradient-to-r from-slate-50 via-white to-slate-50 border border-slate-200 rounded-3xl p-10 max-w-3xl mx-auto">
              <div className="flex items-center justify-center divide-x divide-slate-200">
                <div className="px-10 text-center">
                  <div className="h-12 bg-slate-200 rounded-xl w-20 mx-auto mb-3"></div>
                  <div className="h-5 bg-slate-100 rounded-lg w-28 mx-auto"></div>
                </div>
                <div className="px-10 text-center">
                  <div className="h-12 bg-slate-200 rounded-xl w-16 mx-auto mb-3"></div>
                  <div className="h-5 bg-slate-100 rounded-lg w-32 mx-auto"></div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
      </div>
    </div>
  );
};

export default MockupCategoriesView;