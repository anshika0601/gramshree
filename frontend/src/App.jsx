import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import SellerDashboard from './components/SellerDashboard';
import BuyerMarketplace from './components/BuyerMarketplace';
import LogisticsDashboard from './components/LogisticsDashboard';
import Login from './components/Login';
import './index.css';

function App() {
    // Simple auth check (in production, use proper auth state management)
    const isAuthenticated = () => {
        return localStorage.getItem('userPhone') !== null;
    };

    const getUserRole = () => {
        return localStorage.getItem('userRole') || 'buyer';
    };

    return (
        <Router>
            <div className="App">
                <Routes>
                    <Route path="/login" element={<Login />} />

                    <Route
                        path="/seller"
                        element={
                            isAuthenticated() && getUserRole() === 'seller'
                                ? <SellerDashboard />
                                : <Navigate to="/login" />
                        }
                    />

                    <Route
                        path="/buyer"
                        element={
                            isAuthenticated()
                                ? <BuyerMarketplace />
                                : <Navigate to="/login" />
                        }
                    />

                    <Route
                        path="/logistics"
                        element={
                            isAuthenticated() && getUserRole() === 'logistics'
                                ? <LogisticsDashboard />
                                : <Navigate to="/login" />
                        }
                    />

                    <Route
                        path="/"
                        element={
                            isAuthenticated()
                                ? <Navigate to={`/${getUserRole()}`} />
                                : <Navigate to="/login" />
                        }
                    />
                </Routes>
            </div>
        </Router>
    );
}

export default App;
