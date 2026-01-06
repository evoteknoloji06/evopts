import React, { useState, useEffect } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PlateManagement = () => {
  const [owners, setOwners] = useState([]);
  const [sites, setSites] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    phone: '',
    plates: ['', '', '', '', ''],
    site_id: '',
    block_name: '',
    apartment_number: '',
    status: 'authorized'
  });

  useEffect(() => {
    fetchOwners();
    fetchSites();
  }, []);

  const fetchOwners = async () => {
    try {
      const res = await axios.get(`${API}/plate-owners`);
      setOwners(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchSites = async () => {
    try {
      const res = await axios.get(`${API}/sites`);
      setSites(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSubmit = async () => {
    const validPlates = formData.plates.filter(p => p.trim());
    if (!formData.first_name || !formData.last_name || validPlates.length === 0) return;

    try {
      await axios.post(`${API}/plate-owners`, {...formData, plates: validPlates});
      setShowModal(false);
      fetchOwners();
      resetForm();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Silmek istediğinizden emin misiniz?')) return;
    try {
      await axios.delete(`${API}/plate-owners/${id}`);
      fetchOwners();
    } catch (err) {
      console.error(err);
    }
  };

  const resetForm = () => {
    setFormData({
      first_name: '',
      last_name: '',
      phone: '',
      plates: ['', '', '', '', ''],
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
              <div className="flex gap-2 mt-2">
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
              <input type="text" placeholder="Ad" value={formData.first_name} onChange={(e) => setFormData({...formData, first_name: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              <input type="text" placeholder="Soyad" value={formData.last_name} onChange={(e) => setFormData({...formData, last_name: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              <input type="text" placeholder="Telefon" value={formData.phone} onChange={(e) => setFormData({...formData, phone: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              
              <div>
                <label className="text-sm mb-2 block">Plakalar (Maksimum 5)</label>
                {[0,1,2,3,4].map(i => (
                  <input key={i} type="text" placeholder={`Plaka ${i+1}`} value={formData.plates[i]} onChange={(e) => {
                    const newPlates = [...formData.plates];
                    newPlates[i] = e.target.value.toUpperCase();
                    setFormData({...formData, plates: newPlates});
                  }} className="w-full px-4 py-2 rounded-lg border mb-2" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
                ))}
              </div>

              <select value={formData.site_id} onChange={(e) => setFormData({...formData, site_id: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="">Site Seçin</option>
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
