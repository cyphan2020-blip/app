import { useEffect, useState, useCallback } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Icons
const SearchIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
  </svg>
);

const ScaleIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3" />
  </svg>
);

const BookIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
  </svg>
);

const ShieldIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
  </svg>
);

const DocumentIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
  </svg>
);

const ChevronRightIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
  </svg>
);

const ExternalLinkIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 inline ml-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
  </svg>
);

const MenuIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
  </svg>
);

const CloseIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
  </svg>
);

// Navigation Component
const Navigation = () => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <nav className="bg-slate-900 text-white shadow-lg sticky top-0 z-50" data-testid="main-navigation">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center space-x-2" data-testid="nav-logo">
            <ScaleIcon />
            <span className="font-serif text-xl font-bold">Constitutional Rights</span>
          </Link>
          
          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-6">
            <Link to="/amendments" className="hover:text-amber-400 transition" data-testid="nav-amendments">Amendments</Link>
            <Link to="/cases" className="hover:text-amber-400 transition" data-testid="nav-cases">Case Law</Link>
            <Link to="/faqs" className="hover:text-amber-400 transition" data-testid="nav-faqs">FAQs</Link>
            <Link to="/know-your-rights" className="hover:text-amber-400 transition" data-testid="nav-guides">Know Your Rights</Link>
            <Link to="/search" className="bg-amber-600 hover:bg-amber-700 px-4 py-2 rounded flex items-center space-x-2 transition" data-testid="nav-search">
              <SearchIcon />
              <span>Search</span>
            </Link>
          </div>

          {/* Mobile menu button */}
          <button className="md:hidden" onClick={() => setIsOpen(!isOpen)} data-testid="mobile-menu-toggle">
            {isOpen ? <CloseIcon /> : <MenuIcon />}
          </button>
        </div>

        {/* Mobile Navigation */}
        {isOpen && (
          <div className="md:hidden pb-4 space-y-2" data-testid="mobile-menu">
            <Link to="/amendments" className="block py-2 hover:text-amber-400" onClick={() => setIsOpen(false)}>Amendments</Link>
            <Link to="/cases" className="block py-2 hover:text-amber-400" onClick={() => setIsOpen(false)}>Case Law</Link>
            <Link to="/faqs" className="block py-2 hover:text-amber-400" onClick={() => setIsOpen(false)}>FAQs</Link>
            <Link to="/know-your-rights" className="block py-2 hover:text-amber-400" onClick={() => setIsOpen(false)}>Know Your Rights</Link>
            <Link to="/search" className="block py-2 hover:text-amber-400" onClick={() => setIsOpen(false)}>Search</Link>
          </div>
        )}
      </div>
    </nav>
  );
};

// Footer Component
const Footer = () => (
  <footer className="bg-slate-900 text-white py-8 mt-12" data-testid="footer">
    <div className="max-w-7xl mx-auto px-4">
      <div className="grid md:grid-cols-3 gap-8">
        <div>
          <h3 className="font-serif text-lg font-bold mb-3 flex items-center space-x-2">
            <ScaleIcon />
            <span>Constitutional Rights</span>
          </h3>
          <p className="text-slate-400 text-sm">Educational resource for understanding your constitutional rights. This is not legal advice.</p>
        </div>
        <div>
          <h4 className="font-semibold mb-3">Quick Links</h4>
          <ul className="space-y-2 text-slate-400 text-sm">
            <li><Link to="/amendments/1" className="hover:text-amber-400">First Amendment</Link></li>
            <li><Link to="/amendments/4" className="hover:text-amber-400">Fourth Amendment</Link></li>
            <li><Link to="/know-your-rights" className="hover:text-amber-400">Know Your Rights</Link></li>
          </ul>
        </div>
        <div>
          <h4 className="font-semibold mb-3">Disclaimer</h4>
          <p className="text-slate-400 text-sm">This website provides general information about constitutional rights for educational purposes only. It does not constitute legal advice. Consult a qualified attorney for legal matters.</p>
        </div>
      </div>
      <div className="border-t border-slate-700 mt-8 pt-4 text-center text-slate-500 text-sm">
        © {new Date().getFullYear()} Constitutional Rights Education. All rights reserved.
      </div>
    </div>
  </footer>
);

// Home Page
const Home = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState("");
  const [featuredAmendments, setFeaturedAmendments] = useState([]);
  const [recentCases, setRecentCases] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [amendRes, casesRes] = await Promise.all([
          axios.get(`${API}/amendments/featured`),
          axios.get(`${API}/cases`)
        ]);
        setFeaturedAmendments(amendRes.data);
        setRecentCases(casesRes.data.slice(0, 4));
      } catch (error) {
        console.error("Error fetching data:", error);
      }
    };
    fetchData();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery)}`);
    }
  };

  return (
    <div data-testid="home-page">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 text-white py-20" data-testid="hero-section">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="font-serif text-4xl md:text-5xl lg:text-6xl font-bold mb-6">
            Know Your Constitutional Rights
          </h1>
          <p className="text-xl text-slate-300 mb-8 max-w-3xl mx-auto">
            Understand your rights under the United States Constitution. Search our comprehensive database of amendments, landmark cases, and practical guides.
          </p>
          
          {/* Search Bar */}
          <form onSubmit={handleSearch} className="max-w-2xl mx-auto mb-8">
            <div className="flex rounded-lg overflow-hidden shadow-lg">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search rights, cases, or legal questions..."
                className="flex-1 px-6 py-4 text-gray-900 focus:outline-none"
                data-testid="hero-search-input"
              />
              <button type="submit" className="bg-amber-600 hover:bg-amber-700 px-8 py-4 flex items-center space-x-2 transition" data-testid="hero-search-button">
                <SearchIcon />
                <span>Search</span>
              </button>
            </div>
          </form>

          <div className="flex flex-wrap justify-center gap-4">
            <Link to="/amendments/1" className="bg-white/10 hover:bg-white/20 px-6 py-3 rounded-lg transition" data-testid="quick-link-1st">
              First Amendment
            </Link>
            <Link to="/amendments/4" className="bg-white/10 hover:bg-white/20 px-6 py-3 rounded-lg transition" data-testid="quick-link-4th">
              Fourth Amendment
            </Link>
            <Link to="/know-your-rights" className="bg-amber-600 hover:bg-amber-700 px-6 py-3 rounded-lg transition" data-testid="quick-link-guides">
              Know Your Rights Guides
            </Link>
          </div>
        </div>
      </section>

      {/* Featured Amendments */}
      <section className="py-16 bg-slate-50" data-testid="featured-amendments-section">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-serif text-3xl font-bold text-slate-900 mb-8 text-center">Featured Amendments</h2>
          <div className="grid md:grid-cols-2 gap-6">
            {featuredAmendments.map((amendment) => (
              <Link
                key={amendment.number}
                to={`/amendments/${amendment.number}`}
                className="bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 border-l-4 border-amber-600"
                data-testid={`featured-amendment-${amendment.number}`}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <span className="text-amber-600 font-semibold">Amendment {amendment.number}</span>
                    <h3 className="font-serif text-xl font-bold text-slate-900 mt-1">{amendment.title}</h3>
                    <p className="text-slate-600 mt-2">{amendment.short_description}</p>
                  </div>
                  <ChevronRightIcon />
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Quick Access Cards */}
      <section className="py-16" data-testid="quick-access-section">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-serif text-3xl font-bold text-slate-900 mb-8 text-center">Explore Your Rights</h2>
          <div className="grid md:grid-cols-4 gap-6">
            <Link to="/amendments" className="bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 text-center" data-testid="card-amendments">
              <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <BookIcon />
              </div>
              <h3 className="font-semibold text-lg">All Amendments</h3>
              <p className="text-slate-600 text-sm mt-2">Browse all 27 amendments</p>
            </Link>
            <Link to="/cases" className="bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 text-center" data-testid="card-cases">
              <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <ScaleIcon />
              </div>
              <h3 className="font-semibold text-lg">Case Law</h3>
              <p className="text-slate-600 text-sm mt-2">Landmark Supreme Court decisions</p>
            </Link>
            <Link to="/faqs" className="bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 text-center" data-testid="card-faqs">
              <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <DocumentIcon />
              </div>
              <h3 className="font-semibold text-lg">FAQs</h3>
              <p className="text-slate-600 text-sm mt-2">Common questions answered</p>
            </Link>
            <Link to="/know-your-rights" className="bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 text-center" data-testid="card-guides">
              <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <ShieldIcon />
              </div>
              <h3 className="font-semibold text-lg">Know Your Rights</h3>
              <p className="text-slate-600 text-sm mt-2">Practical scenario guides</p>
            </Link>
          </div>
        </div>
      </section>

      {/* Recent Cases */}
      <section className="py-16 bg-slate-50" data-testid="recent-cases-section">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-serif text-3xl font-bold text-slate-900 mb-8 text-center">Landmark Cases</h2>
          <div className="grid md:grid-cols-2 gap-6">
            {recentCases.map((caseItem) => (
              <div key={caseItem.id} className="bg-white rounded-xl shadow-md p-6" data-testid={`case-card-${caseItem.id}`}>
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-serif text-lg font-bold text-slate-900">{caseItem.case_name}</h3>
                    <p className="text-slate-500 text-sm">{caseItem.citation}</p>
                  </div>
                  <span className="bg-amber-100 text-amber-800 px-2 py-1 rounded text-sm">
                    {caseItem.related_amendments.map(a => `${a}th`).join(", ")}
                  </span>
                </div>
                <p className="text-slate-600 mt-3 text-sm">{caseItem.summary}</p>
                <a href={caseItem.external_link} target="_blank" rel="noopener noreferrer" className="text-amber-600 hover:text-amber-800 text-sm mt-3 inline-block">
                  Read Full Case <ExternalLinkIcon />
                </a>
              </div>
            ))}
          </div>
          <div className="text-center mt-8">
            <Link to="/cases" className="bg-slate-900 text-white px-6 py-3 rounded-lg hover:bg-slate-800 transition" data-testid="view-all-cases">
              View All Cases
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

// Amendments List Page
const AmendmentsList = () => {
  const [amendments, setAmendments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAmendments = async () => {
      try {
        const response = await axios.get(`${API}/amendments`);
        setAmendments(response.data);
      } catch (error) {
        console.error("Error fetching amendments:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchAmendments();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-12" data-testid="amendments-list-page">
      <h1 className="font-serif text-4xl font-bold text-slate-900 mb-2">Constitutional Amendments</h1>
      <p className="text-slate-600 mb-8">The complete list of all 27 amendments to the United States Constitution</p>
      
      <div className="space-y-4">
        {amendments.map((amendment) => (
          <Link
            key={amendment.number}
            to={`/amendments/${amendment.number}`}
            className={`block bg-white rounded-xl shadow-md hover:shadow-xl transition p-6 ${amendment.is_featured ? 'border-l-4 border-amber-600' : ''}`}
            data-testid={`amendment-item-${amendment.number}`}
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3">
                  <span className="bg-slate-900 text-white px-3 py-1 rounded font-bold">{amendment.number}</span>
                  <h2 className="font-serif text-xl font-bold text-slate-900">{amendment.title}</h2>
                  {amendment.is_featured && (
                    <span className="bg-amber-100 text-amber-800 px-2 py-1 rounded text-xs">Featured</span>
                  )}
                </div>
                <p className="text-slate-600 mt-2">{amendment.short_description}</p>
                <p className="text-slate-400 text-sm mt-2">Ratified: {amendment.ratification_date}</p>
              </div>
              <ChevronRightIcon />
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
};

// Amendment Detail Page
const AmendmentDetail = () => {
  const { number } = useParams();
  const [amendment, setAmendment] = useState(null);
  const [relatedCases, setRelatedCases] = useState([]);
  const [relatedFaqs, setRelatedFaqs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [amendRes, casesRes, faqsRes] = await Promise.all([
          axios.get(`${API}/amendments/${number}`),
          axios.get(`${API}/cases?amendment=${number}`),
          axios.get(`${API}/faqs?amendment=${number}`)
        ]);
        setAmendment(amendRes.data);
        setRelatedCases(casesRes.data);
        setRelatedFaqs(faqsRes.data);
      } catch (error) {
        console.error("Error fetching amendment:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [number]);

  if (loading) return <LoadingSpinner />;
  if (!amendment) return <NotFound />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-12" data-testid="amendment-detail-page">
      {/* Header */}
      <div className="bg-gradient-to-br from-slate-900 to-slate-800 text-white rounded-xl p-8 mb-8">
        <div className="flex items-center space-x-2 text-amber-400 mb-2">
          <Link to="/amendments" className="hover:underline">Amendments</Link>
          <span>/</span>
          <span>Amendment {amendment.number}</span>
        </div>
        <h1 className="font-serif text-3xl md:text-4xl font-bold mb-4">
          Amendment {amendment.number}: {amendment.title}
        </h1>
        <p className="text-slate-300">Ratified: {amendment.ratification_date}</p>
      </div>

      <div className="grid lg:grid-cols-3 gap-8">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-8">
          {/* Full Text */}
          <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-full-text">
            <h2 className="font-serif text-xl font-bold text-slate-900 mb-4">Full Text</h2>
            <blockquote className="border-l-4 border-amber-600 pl-4 italic text-slate-700 bg-slate-50 p-4 rounded-r">
              "{amendment.full_text}"
            </blockquote>
          </section>

          {/* Detailed Explanation */}
          <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-explanation">
            <h2 className="font-serif text-xl font-bold text-slate-900 mb-4">Detailed Explanation</h2>
            <div className="prose prose-slate max-w-none">
              {amendment.detailed_explanation.split('\n\n').map((paragraph, idx) => (
                <p key={idx} className="text-slate-700 mb-4 whitespace-pre-wrap">{paragraph}</p>
              ))}
            </div>
          </section>

          {/* Key Points */}
          <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-key-points">
            <h2 className="font-serif text-xl font-bold text-slate-900 mb-4">Key Points</h2>
            <ul className="space-y-3">
              {amendment.key_points.map((point, idx) => (
                <li key={idx} className="flex items-start space-x-3">
                  <span className="bg-amber-100 text-amber-800 w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">{idx + 1}</span>
                  <span className="text-slate-700">{point}</span>
                </li>
              ))}
            </ul>
          </section>

          {/* Practical Applications */}
          <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-applications">
            <h2 className="font-serif text-xl font-bold text-slate-900 mb-4">Practical Applications</h2>
            <ul className="space-y-2">
              {amendment.practical_applications.map((app, idx) => (
                <li key={idx} className="flex items-start space-x-3">
                  <span className="text-green-600 mt-1">✓</span>
                  <span className="text-slate-700">{app}</span>
                </li>
              ))}
            </ul>
          </section>

          {/* Related Cases */}
          {relatedCases.length > 0 && (
            <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-related-cases">
              <h2 className="font-serif text-xl font-bold text-slate-900 mb-4">Related Case Law</h2>
              <div className="space-y-4">
                {relatedCases.map((caseItem) => (
                  <div key={caseItem.id} className="border-b border-slate-100 pb-4 last:border-0">
                    <h3 className="font-semibold text-slate-900">{caseItem.case_name}</h3>
                    <p className="text-slate-500 text-sm">{caseItem.citation}</p>
                    <p className="text-slate-600 mt-2 text-sm">{caseItem.summary}</p>
                    <a href={caseItem.external_link} target="_blank" rel="noopener noreferrer" className="text-amber-600 hover:text-amber-800 text-sm mt-2 inline-block">
                      Read Full Case <ExternalLinkIcon />
                    </a>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Related FAQs */}
          {relatedFaqs.length > 0 && (
            <section className="bg-slate-50 rounded-xl p-6" data-testid="amendment-related-faqs">
              <h2 className="font-serif text-lg font-bold text-slate-900 mb-4">Related FAQs</h2>
              <div className="space-y-4">
                {relatedFaqs.slice(0, 5).map((faq) => (
                  <Link key={faq.id} to={`/faqs#${faq.id}`} className="block hover:bg-white p-3 rounded transition">
                    <p className="text-slate-900 font-medium text-sm">{faq.question}</p>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {/* Navigation */}
          <section className="bg-white rounded-xl shadow-md p-6" data-testid="amendment-navigation">
            <h2 className="font-serif text-lg font-bold text-slate-900 mb-4">Other Amendments</h2>
            <div className="flex flex-wrap gap-2">
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27].map((num) => (
                <Link
                  key={num}
                  to={`/amendments/${num}`}
                  className={`w-10 h-10 flex items-center justify-center rounded transition ${
                    parseInt(number) === num
                      ? 'bg-amber-600 text-white'
                      : 'bg-slate-100 hover:bg-slate-200 text-slate-700'
                  }`}
                >
                  {num}
                </Link>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
};

// Cases List Page
const CasesList = () => {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    const fetchCases = async () => {
      try {
        const url = filter ? `${API}/cases?amendment=${filter}` : `${API}/cases`;
        const response = await axios.get(url);
        setCases(response.data);
      } catch (error) {
        console.error("Error fetching cases:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchCases();
  }, [filter]);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-12" data-testid="cases-list-page">
      <h1 className="font-serif text-4xl font-bold text-slate-900 mb-2">Landmark Case Law</h1>
      <p className="text-slate-600 mb-8">Supreme Court decisions that shaped constitutional rights</p>

      {/* Filter */}
      <div className="mb-8 flex flex-wrap gap-2" data-testid="cases-filter">
        <button
          onClick={() => setFilter("")}
          className={`px-4 py-2 rounded-lg transition ${!filter ? 'bg-slate-900 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
        >
          All
        </button>
        {[1, 4, 5, 6, 14].map((num) => (
          <button
            key={num}
            onClick={() => setFilter(num.toString())}
            className={`px-4 py-2 rounded-lg transition ${filter === num.toString() ? 'bg-amber-600 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
          >
            Amendment {num}
          </button>
        ))}
      </div>

      <div className="space-y-6">
        {cases.map((caseItem) => (
          <div key={caseItem.id} className="bg-white rounded-xl shadow-md p-6" data-testid={`case-item-${caseItem.id}`}>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="flex-1">
                <h2 className="font-serif text-xl font-bold text-slate-900">{caseItem.case_name}</h2>
                <p className="text-slate-500">{caseItem.citation}</p>
              </div>
              <div className="flex flex-wrap gap-2">
                {caseItem.related_amendments.map((num) => (
                  <Link key={num} to={`/amendments/${num}`} className="bg-amber-100 text-amber-800 px-3 py-1 rounded text-sm hover:bg-amber-200">
                    Amendment {num}
                  </Link>
                ))}
              </div>
            </div>
            
            <div className="mt-4 space-y-3">
              <div>
                <h3 className="font-semibold text-slate-900">Summary</h3>
                <p className="text-slate-600">{caseItem.summary}</p>
              </div>
              <div>
                <h3 className="font-semibold text-slate-900">Significance</h3>
                <p className="text-slate-600">{caseItem.significance}</p>
              </div>
              <div>
                <h3 className="font-semibold text-slate-900">Holding</h3>
                <p className="text-slate-600 italic">"{caseItem.holding}"</p>
              </div>
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
              <div className="flex flex-wrap gap-2">
                {caseItem.tags.map((tag) => (
                  <span key={tag} className="bg-slate-100 text-slate-600 px-2 py-1 rounded text-xs">{tag}</span>
                ))}
              </div>
              <a href={caseItem.external_link} target="_blank" rel="noopener noreferrer" className="text-amber-600 hover:text-amber-800 font-medium">
                Read Full Case <ExternalLinkIcon />
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// FAQs Page
const FAQsPage = () => {
  const [faqs, setFaqs] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [loading, setLoading] = useState(true);
  const [expandedFaq, setExpandedFaq] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [faqsRes, catsRes] = await Promise.all([
          axios.get(`${API}/faqs`),
          axios.get(`${API}/faqs/categories`)
        ]);
        setFaqs(faqsRes.data);
        setCategories(catsRes.data);
      } catch (error) {
        console.error("Error fetching FAQs:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const filteredFaqs = selectedCategory
    ? faqs.filter(faq => faq.category === selectedCategory)
    : faqs;

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-12" data-testid="faqs-page">
      <h1 className="font-serif text-4xl font-bold text-slate-900 mb-2">Frequently Asked Questions</h1>
      <p className="text-slate-600 mb-8">Common questions about your constitutional rights</p>

      {/* Category Filter */}
      <div className="mb-8 flex flex-wrap gap-2" data-testid="faqs-filter">
        <button
          onClick={() => setSelectedCategory("")}
          className={`px-4 py-2 rounded-lg transition ${!selectedCategory ? 'bg-slate-900 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
        >
          All Categories
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`px-4 py-2 rounded-lg transition ${selectedCategory === cat ? 'bg-amber-600 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {filteredFaqs.map((faq) => (
          <div key={faq.id} id={faq.id} className="bg-white rounded-xl shadow-md overflow-hidden" data-testid={`faq-item-${faq.id}`}>
            <button
              onClick={() => setExpandedFaq(expandedFaq === faq.id ? null : faq.id)}
              className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-slate-50 transition"
            >
              <span className="font-semibold text-slate-900 pr-4">{faq.question}</span>
              <svg
                className={`w-5 h-5 text-slate-500 transform transition ${expandedFaq === faq.id ? 'rotate-180' : ''}`}
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            {expandedFaq === faq.id && (
              <div className="px-6 pb-6">
                <p className="text-slate-600 whitespace-pre-wrap">{faq.answer}</p>
                <div className="mt-4 flex flex-wrap gap-2">
                  <span className="bg-slate-100 text-slate-600 px-2 py-1 rounded text-xs">{faq.category}</span>
                  {faq.related_amendments.map((num) => (
                    <Link key={num} to={`/amendments/${num}`} className="bg-amber-100 text-amber-800 px-2 py-1 rounded text-xs hover:bg-amber-200">
                      Amendment {num}
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

// Know Your Rights Page
const KnowYourRightsPage = () => {
  const [guides, setGuides] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchGuides = async () => {
      try {
        const response = await axios.get(`${API}/know-your-rights`);
        setGuides(response.data);
      } catch (error) {
        console.error("Error fetching guides:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchGuides();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-12" data-testid="know-your-rights-page">
      <h1 className="font-serif text-4xl font-bold text-slate-900 mb-2">Know Your Rights</h1>
      <p className="text-slate-600 mb-8">Practical guides for common scenarios involving your constitutional rights</p>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {guides.map((guide) => (
          <GuideCard key={guide.id} guide={guide} />
        ))}
      </div>
    </div>
  );
};

// Guide Card Component
const GuideCard = ({ guide }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="bg-white rounded-xl shadow-md overflow-hidden" data-testid={`guide-card-${guide.id}`}>
      <div className="bg-gradient-to-br from-slate-900 to-slate-800 text-white p-6">
        <div className="flex items-center space-x-3 mb-3">
          <ShieldIcon />
          <h2 className="font-serif text-xl font-bold">{guide.title}</h2>
        </div>
        <p className="text-slate-300 text-sm">{guide.description}</p>
      </div>
      
      <div className="p-6">
        {/* Your Rights */}
        <div className="mb-4">
          <h3 className="font-semibold text-green-700 mb-2 flex items-center">
            <span className="mr-2">✓</span> Your Rights
          </h3>
          <ul className="text-sm space-y-1">
            {guide.your_rights.slice(0, isExpanded ? undefined : 3).map((right, idx) => (
              <li key={idx} className="text-slate-600">• {right}</li>
            ))}
          </ul>
        </div>

        {isExpanded && (
          <>
            {/* What To Do */}
            <div className="mb-4">
              <h3 className="font-semibold text-blue-700 mb-2 flex items-center">
                <span className="mr-2">→</span> What To Do
              </h3>
              <ul className="text-sm space-y-1">
                {guide.what_to_do.map((action, idx) => (
                  <li key={idx} className="text-slate-600">• {action}</li>
                ))}
              </ul>
            </div>

            {/* What NOT To Do */}
            <div className="mb-4">
              <h3 className="font-semibold text-red-700 mb-2 flex items-center">
                <span className="mr-2">✕</span> What NOT To Do
              </h3>
              <ul className="text-sm space-y-1">
                {guide.what_not_to_do.map((action, idx) => (
                  <li key={idx} className="text-slate-600">• {action}</li>
                ))}
              </ul>
            </div>

            {/* Related */}
            <div className="border-t pt-4 mt-4">
              <div className="flex flex-wrap gap-2">
                {guide.related_amendments.map((num) => (
                  <Link key={num} to={`/amendments/${num}`} className="bg-amber-100 text-amber-800 px-2 py-1 rounded text-xs hover:bg-amber-200">
                    Amendment {num}
                  </Link>
                ))}
              </div>
              {guide.related_cases.length > 0 && (
                <p className="text-xs text-slate-500 mt-2">Related cases: {guide.related_cases.join(", ")}</p>
              )}
            </div>
          </>
        )}

        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full mt-4 text-amber-600 hover:text-amber-800 font-medium text-sm"
        >
          {isExpanded ? "Show Less" : "Read More"}
        </button>
      </div>
    </div>
  );
};

// Search Page
const SearchPage = () => {
  const [searchParams] = useSearchParams();
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const navigate = useNavigate();

  const performSearch = useCallback(async (searchQuery) => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    try {
      const response = await axios.get(`${API}/search?q=${encodeURIComponent(searchQuery)}`);
      setResults(response.data);
      setSearched(true);
    } catch (error) {
      console.error("Error searching:", error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const q = searchParams.get("q");
    if (q) {
      setQuery(q);
      performSearch(q);
    }
  }, [searchParams, performSearch]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (query.trim()) {
      navigate(`/search?q=${encodeURIComponent(query)}`);
      performSearch(query);
    }
  };

  const getResultLink = (result) => {
    switch (result.type) {
      case "amendment":
        return `/amendments/${result.id}`;
      case "case":
        return `/cases`;
      case "faq":
        return `/faqs#${result.id}`;
      case "guide":
        return `/know-your-rights`;
      default:
        return "/";
    }
  };

  const getTypeLabel = (type) => {
    switch (type) {
      case "amendment": return "Amendment";
      case "case": return "Case Law";
      case "faq": return "FAQ";
      case "guide": return "Guide";
      default: return type;
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12" data-testid="search-page">
      <h1 className="font-serif text-4xl font-bold text-slate-900 mb-8 text-center">Search Constitutional Rights</h1>

      <form onSubmit={handleSearch} className="mb-8">
        <div className="flex rounded-lg overflow-hidden shadow-lg border border-slate-200">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search amendments, cases, FAQs, or guides..."
            className="flex-1 px-6 py-4 focus:outline-none"
            data-testid="search-input"
          />
          <button type="submit" className="bg-amber-600 hover:bg-amber-700 text-white px-8 py-4 flex items-center space-x-2 transition" data-testid="search-button">
            <SearchIcon />
            <span>Search</span>
          </button>
        </div>
      </form>

      {/* Search Suggestions */}
      {!searched && (
        <div className="bg-slate-50 rounded-xl p-6 mb-8" data-testid="search-suggestions">
          <h2 className="font-semibold text-slate-900 mb-4">Popular Searches</h2>
          <div className="flex flex-wrap gap-2">
            {["filming police", "traffic stop", "search and seizure", "miranda rights", "free speech", "warrant", "consent to search", "right to remain silent"].map((term) => (
              <button
                key={term}
                onClick={() => {
                  setQuery(term);
                  navigate(`/search?q=${encodeURIComponent(term)}`);
                  performSearch(term);
                }}
                className="bg-white px-4 py-2 rounded-lg shadow hover:shadow-md transition text-sm"
              >
                {term}
              </button>
            ))}
          </div>
        </div>
      )}

      {loading && <LoadingSpinner />}

      {/* Results */}
      {searched && !loading && (
        <div data-testid="search-results">
          <p className="text-slate-600 mb-4">{results.length} results found for "{searchParams.get("q")}"</p>
          
          {results.length === 0 ? (
            <div className="bg-slate-50 rounded-xl p-8 text-center">
              <p className="text-slate-600">No results found. Try different keywords.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {results.map((result, idx) => (
                <Link
                  key={idx}
                  to={getResultLink(result)}
                  className="block bg-white rounded-xl shadow-md hover:shadow-lg transition p-6"
                  data-testid={`search-result-${idx}`}
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <span className={`text-xs px-2 py-1 rounded ${
                        result.type === 'amendment' ? 'bg-amber-100 text-amber-800' :
                        result.type === 'case' ? 'bg-blue-100 text-blue-800' :
                        result.type === 'faq' ? 'bg-green-100 text-green-800' :
                        'bg-purple-100 text-purple-800'
                      }`}>
                        {getTypeLabel(result.type)}
                      </span>
                      <h3 className="font-semibold text-slate-900 mt-2">{result.title}</h3>
                      <p className="text-slate-600 text-sm mt-1">{result.snippet}...</p>
                    </div>
                    <ChevronRightIcon />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// Loading Spinner
const LoadingSpinner = () => (
  <div className="flex items-center justify-center py-20" data-testid="loading-spinner">
    <div className="animate-spin rounded-full h-12 w-12 border-4 border-amber-600 border-t-transparent"></div>
  </div>
);

// 404 Page
const NotFound = () => (
  <div className="max-w-7xl mx-auto px-4 py-20 text-center" data-testid="not-found-page">
    <h1 className="font-serif text-4xl font-bold text-slate-900 mb-4">Page Not Found</h1>
    <p className="text-slate-600 mb-8">The page you're looking for doesn't exist.</p>
    <Link to="/" className="bg-amber-600 text-white px-6 py-3 rounded-lg hover:bg-amber-700 transition">
      Return Home
    </Link>
  </div>
);

// Main App
function App() {
  return (
    <div className="App min-h-screen bg-slate-100 flex flex-col">
      <BrowserRouter>
        <Navigation />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/amendments" element={<AmendmentsList />} />
            <Route path="/amendments/:number" element={<AmendmentDetail />} />
            <Route path="/cases" element={<CasesList />} />
            <Route path="/faqs" element={<FAQsPage />} />
            <Route path="/know-your-rights" element={<KnowYourRightsPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
        <Footer />
      </BrowserRouter>
    </div>
  );
}

export default App;
