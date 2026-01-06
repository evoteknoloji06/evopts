import { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import SiteManagement from './pages/SiteManagement';
import PlateManagement from './pages/PlateManagement';
import CameraManagement from './pages/CameraManagement';
import DoorManagement from './pages/DoorManagement';
import Layout from './components/Layout';
import './App.css';

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/sites" element={<SiteManagement />} />
          <Route path="/plates" element={<PlateManagement />} />
          <Route path="/cameras" element={<CameraManagement />} />
          <Route path="/doors" element={<DoorManagement />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
