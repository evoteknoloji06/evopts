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


const CameraManagement = () => {
  const [cameras, setCameras] = useState([]);
  const [doors, setDoors] = useState([]);
  const [availableSlots, setAvailableSlots] = useState([1, 2, 3, 4]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    camera_type: 'webcam',
    direction: 'entrance',
    slot: 1,
    source: '',
    username: '',
    password: '',
    door_id: ''
  });

  useEffect(() => {
    fetchCameras();
    fetchDoors();
    fetchAvailableSlots();
  }, []);

  const fetchCameras = async () => {
    try {
      const res = await axios.get(`${API}/cameras`);
      setCameras(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchDoors = async () => {
    try {
      const res = await axios.get(`${API}/doors`);
      setDoors(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAvailableSlots = async () => {
    try {
      const res = await axios.get(`${API}/cameras/available-slots`);
      setAvailableSlots(res.data.available_slots);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.source) {
      alert('Lütfen kamera adı ve kaynak bilgisini girin!');
      return;
    }
    try {
      console.log('Kamera ekleniyor:', formData);
      const response = await axios.post(`${API}/cameras`, formData);
      console.log('Kamera eklendi:', response.data);
      setShowModal(false);
      fetchCameras();
      fetchAvailableSlots();
      resetForm();
      alert('Kamera başarıyla eklendi!');
    } catch (err) {
      console.error('Kamera ekleme hatası:', err);
      const errorMsg = err.response?.data?.detail || err.message || 'Bilinmeyen hata';
      alert(`HATA: ${errorMsg}`);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Silmek istediğinizden emin misiniz?')) return;
    try {
      await axios.delete(`${API}/cameras/${id}`);
      fetchCameras();
      fetchAvailableSlots();
    } catch (err) {
      console.error(err);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      camera_type: 'webcam',
      direction: 'entrance',
      slot: availableSlots[0] || 1,
      source: '',
      username: '',
      password: '',
      door_id: ''
    });
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold" style={{ color: '#10b981' }}>Kamera Yönetimi</h2>
        <button
          onClick={() => setShowModal(true)}
          disabled={availableSlots.length === 0}
          className="px-6 py-2 rounded-lg font-medium"
          style={{ backgroundColor: availableSlots.length > 0 ? '#10b981' : '#6b7280', color: '#000' }}
        >
          <i className="fas fa-plus mr-2"></i>Yeni Kamera
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cameras.filter(c => c.is_active).map(camera => (
          <div key={camera.id} className="p-4 rounded-lg border" style={{ backgroundColor: '#151a21', borderColor: '#1e252f' }}>
            <div className="flex justify-between items-start mb-3">
              <div>
                <h4 className="font-bold text-lg">{camera.name}</h4>
                <p className="text-sm" style={{ color: '#9ca3af' }}>
                  {camera.camera_type === 'webcam' ? 'Webcam' : 'RTSP'} | {camera.direction === 'entrance' ? 'Giriş' : 'Çıkış'} | Slot {camera.slot}
                </p>
              </div>
              <button onClick={() => handleDelete(camera.id)} className="text-red-500 hover:text-red-400">
                <i className="fas fa-trash"></i>
              </button>
            </div>
            <div className="text-sm" style={{ color: '#9ca3af' }}>
              <p>Kaynak: {camera.source}</p>
              {camera.door_id && <p>Kapı ID: {camera.door_id}</p>}
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="p-6 rounded-xl w-[500px]" style={{ backgroundColor: '#151a21' }}>
            <h3 className="text-lg font-bold mb-4">Yeni Kamera Ekle</h3>
            
            <div className="space-y-3">
              <input type="text" placeholder="Kamera Adı" value={formData.name} onChange={(e) => setFormData({...formData, name: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              
              <select value={formData.camera_type} onChange={(e) => setFormData({...formData, camera_type: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="webcam">Webcam</option>
                <option value="rtsp">RTSP</option>
              </select>

              <select value={formData.direction} onChange={(e) => setFormData({...formData, direction: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="entrance">Giriş Kamerası</option>
                <option value="exit">Çıkış Kamerası</option>
              </select>

              <select value={formData.slot} onChange={(e) => setFormData({...formData, slot: parseInt(e.target.value)})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                {availableSlots.map(slot => (
                  <option key={slot} value={slot}>Slot {slot}</option>
                ))}
              </select>

              {formData.camera_type === 'webcam' ? (
                <input type="text" placeholder="Kamera ID (ör: 0)" value={formData.source} onChange={(e) => setFormData({...formData, source: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
              ) : (
                <>
                  <input type="text" placeholder="RTSP URL" value={formData.source} onChange={(e) => setFormData({...formData, source: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
                  <input type="text" placeholder="Kullanıcı Adı" value={formData.username} onChange={(e) => setFormData({...formData, username: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
                  <input type="password" placeholder="Şifre" value={formData.password} onChange={(e) => setFormData({...formData, password: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }} />
                </>
              )}

              <select value={formData.door_id} onChange={(e) => setFormData({...formData, door_id: e.target.value})} className="w-full px-4 py-2 rounded-lg border" style={{ backgroundColor: '#1e252f', borderColor: '#2d3748', color: '#e2e8f0' }}>
                <option value="">Kapı Seçin (Opsiyonel)</option>
                {doors.map(door => (
                  <option key={door.id} value={door.id}>{door.name}</option>
                ))}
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

export default CameraManagement;
