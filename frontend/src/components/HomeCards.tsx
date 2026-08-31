import { ScraperType } from "../App";
import { FiShoppingBag, FiBriefcase, FiAward } from "react-icons/fi";

interface HomeCardsProps {
  onSelect: (type: ScraperType) => void;
}

export function HomeCards({ onSelect }: HomeCardsProps) {
  return (
    <section>
      <div className="text-center mb-10">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          Choose a scraping type
        </h2>
        <p className="text-gray-600 max-w-md mx-auto">
          Select what you want to scrape. Paste any public (no-login) website
          URL and preview results before scraping.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
        <button
          onClick={() => onSelect("ecommerce")}
          className="group bg-white border-2 border-gray-200 rounded-xl p-8 text-center transition-all duration-200 hover:border-blue-400 hover:shadow-xl hover:-translate-y-1"
        >
          <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-blue-200 transition-colors">
            <FiShoppingBag className="text-3xl text-blue-600" />
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            E-commerce Products
          </h3>
          <p className="text-gray-600 text-sm">
            Scrape product listings (titles, prices, availability, ratings)
          </p>
        </button>

        <button
          onClick={() => onSelect("jobs")}
          className="group bg-white border-2 border-gray-200 rounded-xl p-8 text-center transition-all duration-200 hover:border-indigo-400 hover:shadow-xl hover:-translate-y-1"
        >
          <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-indigo-200 transition-colors">
            <FiBriefcase className="text-3xl text-indigo-600" />
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Job Listings
          </h3>
          <p className="text-gray-600 text-sm">
            Scrape job postings (titles, companies, locations, tags)
          </p>
        </button>

        <button
          onClick={() => onSelect("scholarships")}
          className="group bg-white border-2 border-gray-200 rounded-xl p-8 text-center transition-all duration-200 hover:border-purple-400 hover:shadow-xl hover:-translate-y-1"
        >
          <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-purple-200 transition-colors">
            <FiAward className="text-3xl text-purple-600" />
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Scholarships & Internships
          </h3>
          <p className="text-gray-600 text-sm">
            Extract scholarships, internships, grants from any website
          </p>
        </button>
      </div>
    </section>
  );
}
