import React, { useState, useEffect } from 'react';
import axios from 'axios';

const PlateManagement = () => {
  const [owners, setOwners] = useState([]);
  const [sites, setSites] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    phone: '',
    plates: [''],
    site_id: '',
    block_name: '',
    apartment_number: '',
    status: 'authorized'
  });

  // Backend URL otomatik tespit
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

  useEffect(() => {
    console.log('Backend API URL:', API);
    fetchOwners();
    fetchSites();
  }, []);

  const fetchOwners = async () => {
    try {
      console.log('Fetching owners from:', `${API}/plate-owners`);
      const res = await axios.get(`${API}/plate-owners`);
      console.log('Owners fetched:', res.data);
      setOwners(res.data);
    } catch (err) {
      console.error('Plaka sahipleri yüklenemedi:', err);
      console.error('Error details:', err.response);
    }
  };

  const fetchSites = async () => {
    try {
      const res = await axios.get(`${API}/sites`);
      setSites(res.data);
    } catch (err) {
      console.error('Siteler yüklenemedi:', err);
    }
  };

  const addPlateField = () => {
    if (formData.plates.length < 5) {
      setFormData({...formData, plates: [...formData.plates, '']});
    } else {
      alert('Maksimum 5 plaka ekleyebilirsiniz!');
    }
  };

  const removePlateField = (index) => {
    const newPlates = formData.plates.filter((_, i) => i !== index);
    if (newPlates.length === 0) {
      newPlates.push('');
    }
    setFormData({...formData, plates: newPlates});
  };

  const updatePlate = (index, value) => {
    const newPlates = [...formData.plates];
    newPlates[index] = value.toUpperCase();
    setFormData({...formData, plates: newPlates});
  };

  const handleSubmit = async () => {
    const validPlates = formData.plates.filter(p => p.trim());
    
    if (!formData.first_name || !formData.last_name) {
      alert('Ad ve soyad zorunludur!');
      return;
    }
    
    if (validPlates.length === 0) {
      alert('En az bir plaka girmelisiniz!');
      return;
    }

    const requestData = {
      first_name: formData.first_name,
      last_name: formData.last_name,
      phone: formData.phone || '',
      plates: validPlates,
      site_id: formData.site_id || '',
      block_name: formData.block_name || '',
      apartment_number: formData.apartment_number || '',
      status: formData.status
    };

    try {
      console.log('Sending POST request to:', `${API}/plate-owners`);
      console.log('Request data:', requestData);
      
      const response = await axios.post(`${API}/plate-owners`, requestData);
      
      console.log('Response:', response.data);
      setShowModal(false);
      fetchOwners();
      resetForm();
      alert('Plaka sahibi başarıyla eklendi!');
    } catch (err) {
      console.error('Hata detayları:', err);
      console.error('Response:', err.response);
      console.error('Status:', err.response?.status);
      console.error('Data:', err.response?.data);
      
      let errorMsg = 'Bilinmeyen hata';
      if (err.response) {
        errorMsg = `HTTP ${err.response.status}: ${err.response.data?.detail || JSON.stringify(err.response.data)}`;
      } else if (err.request) {
        errorMsg = 'Backend\'e ulaşılamıyor. Backend çalışıyor mu kontrol edin!';
      } else {
        errorMsg = err.message;
      }
      
      alert(`HATA: ${errorMsg}\n\nBackend URL: ${API}`);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Silmek istediğinizden emin misiniz?')) return;
    try {
      await axios.delete(`${API}/plate-owners/${id}`);
      fetchOwners();
      alert('Başarıyla silindi!');
    } catch (err) {
      console.error('Hata:', err);
      alert(`HATA: ${err.response?.data?.detail || err.message}`);
    }
  };

  const resetForm = () => {
    setFormData({
      first_name: '',
      last_name: '',
      phone: '',
      plates: [''],
      site_id: '',
      block_name: '',
      apartment_number: '',
      status: 'authorized'
    });
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold" style={{ color: '#10b981' }}>Plaka Yönetimi</h2>
        <button
          onClick={() => setShowModal(true)}
          className="px-6 py-2 rounded-lg font-medium"
          style={{ backgroundColor: '#10b981', color: '#000' }}
        >
          <i className="fas fa-plus mr-2"></i>Yeni Ekle
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {owners.map(owner => (
          <div key={owner.id} className="p-4 rounded-lg border flex justify-between items-center" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
            <div>
              <h4 className="font-bold">{owner.first_name} {owner.last_name}</h4>
              <p className="text-sm" style={{ color: '#9ca3af' }}>{owner.phone}</p>
              <div className="flex gap-2 mt-2 flex-wrap">
                {owner.plates.map((plate, idx) => (
                  <span key={idx} className="px-3 py-1 rounded text-sm" style={{ backgroundColor: owner.status === 'authorized' ? '#10b981' : '#ef4444', color: '#000' }}>
                    {plate}
                  </span>
                ))}
              </div>
            </div>
            <button onClick={() => handleDelete(owner.id)} className="text-red-500 hover:text-red-400">
              <i className="fas fa-trash"></i>
            </button>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="p-6 rounded-xl w-[600px] max-h-[90vh] overflow-y-auto" style={{ backgroundColor: '#151a21' }}>
            <h3 className="text-lg font-bold mb-4">Plaka Sahibi Ekle</h3>
            
            <div className="space-y-3">
              <input type="text" placeholder="Ad *" value={formData.first_name} onChange={(e) => setFormData({...formData, first_name: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              
              <input type="text" placeholder="Soyad *" value={formData.last_name} onChange={(e) => setFormData({...formData, last_name: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              
              <input type="text" placeholder="Telefon" value={formData.phone} onChange={(e) => setFormData({...formData, phone: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              
              <div>
                <label className="text-sm mb-2 block">Plakalar (Maksimum 5)</label>
                {formData.plates.map((plate, index) => (
                  <div key={index} className="flex gap-2 mb-2">
                    <input
                      type="text"
                      placeholder={`Plaka ${index + 1} (ör: 34 ABC 1234)`}
                      value={plate}
                      onChange={(e) => updatePlate(index, e.target.value)}
                      className="flex-1 px-4 py-2 rounded-lg border"
                      style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}
                    />
                    {formData.plates.length > 1 && (
                      <button
                        onClick={() => removePlateField(index)}
                        className="px-3 py-2 rounded-lg"
                        style={{ backgroundColor: '#ef4444', color: '#fff' }}
                      >
                        <i className="fas fa-minus"></i>
                      </button>
                    )}
                  </div>
                ))}
                {formData.plates.length < 5 && (
                  <button
                    onClick={addPlateField}
                    className="w-full px-4 py-2 rounded-lg border border-dashed mt-2"
                    style={{ borderColor: '#2d3748', color: '#10b981' }}
                  >
                    <i className="fas fa-plus mr-2"></i>Plaka Ekle
                  </button>
                )}
              </div>

              <select value={formData.site_id} onChange={(e) => setFormData({...formData, site_id: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="">Site Seçin (Opsiyonel)</option>
                {sites.map(site => (
                  <option key={site.id} value={site.id}>{site.name}</option>
                ))}
              </select>

              <select value={formData.status} onChange={(e) => setFormData({...formData, status: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="authorized">İzinli</option>
                <option value="banned">Yasaklı</option>
              </select>
            </div>

            <div className="flex gap-3 mt-6">
              <button onClick={handleSubmit} className="flex-1 px-4 py-2 rounded-lg" style={{ backgroundColor: '#10b981', color: '#000' }}>Kaydet</button>
              <button onClick={() => { setShowModal(false); resetForm(); }} className="flex-1 px-4 py-2 rounded-lg" style={{ backgroundColor: '#2d3748', color: '#e2e8f0' }}>İptal</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default PlateManagement;
