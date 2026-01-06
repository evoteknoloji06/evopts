import React, { useState, useEffect } from 'react';
import axios from 'axios';


const getBackendURL = () => {
  // Önizleme ortamında
  if (window.location.hostname.includes('emergentagent.com') || window.location.hostname.includes('preview')) {
    return window.location.origin;
  }
  // Yerel geliştirme
  if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    return 'http://localhost:8001';
  }
  // Fallback
  return process.env.REACT_APP_BACKEND_URL || window.location.origin;
};

const API = `${getBackendURL()}/api`;


const SiteManagement = () => {
  const [sites, setSites] = useState([]);
  const [siteName, setSiteName] = useState('');
  const [selectedSite, setSelectedSite] = useState(null);
  const [blockName, setBlockName] = useState('');
  const [apartmentCount, setApartmentCount] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchSites();
  }, []);

  const fetchSites = async () => {
    try {
      const response = await axios.get(`${API}/sites`);
      setSites(response.data);
    } catch (error) {
      console.error('Error:', error);
    }
  };

  const handleAddSite = async () => {
    if (!siteName.trim()) {
      alert('Lütfen site adı girin!');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API}/sites`, { name: siteName });
      console.log('Site eklendi:', response.data);
      setSiteName('');
      fetchSites();
      alert('Site başarıyla eklendi!');
    } catch (error) {
      console.error('Site ekleme hatası:', error);
      alert(`HATA: ${error.response?.data?.detail || error.message || 'Bilinmeyen hata'}`);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSite = async (siteId) => {
    if (!window.confirm('Silmek istediğinizden emin misiniz?')) return;
    try {
      await axios.delete(`${API}/sites/${siteId}`);
      fetchSites();
    } catch (error) {
      console.error('Error:', error);
    }
  };

  const handleAddBlock = async () => {
    if (!selectedSite || !blockName.trim() || !apartmentCount) return;
    setLoading(true);
    try {
      await axios.post(`${API}/sites/blocks`, {
        site_id: selectedSite.id,
        name: blockName,
        apartment_count: parseInt(apartmentCount)
      });
      setBlockName('');
      setApartmentCount('');
      fetchSites();
      setSelectedSite(null);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-6" style={{ color: '#10b981' }}>Site Yönetimi</h2>
      
      <div className="mb-8 p-6 rounded-xl border" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
        <h3 className="text-lg font-semibold mb-4">Yeni Site Ekle</h3>
        <div className="flex gap-4">
          <input
            type="text"
            value={siteName}
            onChange={(e) => setSiteName(e.target.value)}
            placeholder="Site Adı (ör: A Sitesi)"
            className="flex-1 px-4 py-2 rounded-lg border"
            style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}
          />
          <button
            onClick={handleAddSite}
            disabled={loading}
            className="px-6 py-2 rounded-lg font-medium"
            style={{ backgroundColor: '#10b981', color: '#000' }}
          >
            Ekle
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {sites.map(site => (
          <div key={site.id} className="p-4 rounded-lg border" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
            <div className="flex justify-between items-center mb-3">
              <h4 className="font-bold text-lg" style={{ color: '#10b981' }}>{site.name}</h4>
              <button onClick={() => handleDeleteSite(site.id)} className="text-red-500 hover:text-red-400">
                <i className="fas fa-trash"></i>
              </button>
            </div>
            <button
              onClick={() => setSelectedSite(site)}
              className="w-full px-4 py-2 rounded-lg text-sm"
              style={{ backgroundColor: '#2d3748', color: '#10b981' }}
            >
              Blok Ekle
            </button>
            {site.blocks && site.blocks.length > 0 ? (
              <div className="mt-3 space-y-2">
                {site.blocks.map((block, idx) => (
                  <div key={idx} className="flex justify-between text-sm p-2 rounded" style={{ backgroundColor: '#1e252f' }}>
                    <span>{block.name}</span>
                    <span>{block.apartment_count} Daire</span>
                  </div>
                ))}
              </div>
            ) : null}
          </div>
        ))}
      </div>

      {selectedSite ? (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="p-6 rounded-xl w-96" style={{ backgroundColor: '#151a21' }}>
            <h3 className="text-lg font-bold mb-4">{selectedSite.name} - Blok Ekle</h3>
            <input
              type="text"
              value={blockName}
              onChange={(e) => setBlockName(e.target.value)}
              placeholder="Blok Adı (ör: A Blok)"
              className="w-full px-4 py-2 rounded-lg border mb-3"
              style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}
            />
            <input
              type="number"
              value={apartmentCount}
              onChange={(e) => setApartmentCount(e.target.value)}
              placeholder="Daire Sayısı"
              className="w-full px-4 py-2 rounded-lg border mb-4"
              style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}
            />
            <div className="flex gap-3">
              <button onClick={handleAddBlock} className="flex-1 px-4 py-2 rounded-lg" style={{ backgroundColor: '#10b981', color: '#000' }}>
                Ekle
              </button>
              <button onClick={() => setSelectedSite(null)} className="flex-1 px-4 py-2 rounded-lg" style={{ backgroundColor: '#2d3748', color: '#e2e8f0' }}>
                İptal
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};

export default SiteManagement;
