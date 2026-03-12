import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { listingsAPI, ordersAPI, handleAPIError } from '../services/api';

const SellerDashboard = () => {
    const [listings, setListings] = useState([]);
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showNewListingForm, setShowNewListingForm] = useState(false);
    const navigate = useNavigate();

    const userPhone = localStorage.getItem('userPhone');
    const userName = localStorage.getItem('userName') || `किसान ${userPhone?.slice(-4)}`;

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            setLoading(true);
            const [listingsRes, ordersRes] = await Promise.all([
                listingsAPI.getSellerListings(userPhone),
                ordersAPI.getAll(userPhone, 'seller')
            ]);
            setListings(listingsRes.data);
            setOrders(ordersRes.data);
        } catch (error) {
            console.error('Error fetching data:', error);
            alert(handleAPIError(error));
        } finally {
            setLoading(false);
        }
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/login');
    };

    const handleNewListing = async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);

        try {
            await listingsAPI.create({
                product_name: formData.get('product_name'),
                quantity: parseFloat(formData.get('quantity')),
                unit: formData.get('unit'),
                location_landmark: formData.get('location_landmark'),
                final_price: parseFloat(formData.get('final_price')),
                description: formData.get('description'),
            }, userPhone);

            setShowNewListingForm(false);
            fetchData();
            alert('✅ नई लिस्टिंग सफलतापूर्वक बनी! / Listing created successfully!');
        } catch (error) {
            alert(handleAPIError(error));
        }
    };

    const getStatusBadgeClass = (status) => {
        const statusMap = {
            'live': 'badge-success',
            'sold': 'badge-info',
            'pending': 'badge-warning',
            'cancelled': 'badge-error',
        };
        return `badge ${statusMap[status.toLowerCase()] || 'badge-info'}`;
    };

    if (loading) {
        return (
            <div style={styles.loadingContainer}>
                <div className="spinner"></div>
                <p>लोड हो रहा है... / Loading...</p>
            </div>
        );
    }

    return (
        <div style={styles.container}>
            {/* Header */}
            <header style={styles.header}>
                <div className="container flex justify-between items-center">
                    <div>
                        <h1 style={styles.logo}>🌾 GramShree</h1>
                        <p style={styles.subtitle}>नमस्ते, {userName}</p>
                    </div>
                    <button onClick={handleLogout} className="btn-outline">
                        बाहर जाएं / Logout
                    </button>
                </div>
            </header>

            <div className="container" style={styles.main}>
                {/* Info Panel */}
                <div style={styles.infoPanel} className="card">
                    <h2>📞 वॉइस कॉल से प्रोडक्ट लिस्ट करें</h2>
                    <p>कॉल करें: <strong>1800-XXX-XXXX</strong></p>
                    <p style={styles.infoText}>
                        हमें कॉल करें और बोलें: "मेरे पास 20 किलो गहत दाल है पोस्ट ऑफिस के पास"
                    </p>
                    <p style={styles.infoText}>
                        हम आपकी लिस्टिंग बना देंगे और SMS भेजेंगे!
                    </p>
                </div>

                {/* Stats */}
                <div className="grid grid-3" style={styles.statsGrid}>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>{listings.length}</div>
                        <div style={styles.statLabel}>कुल लिस्टिंग / Total Listings</div>
                    </div>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>{orders.filter(o => o.status === 'confirmed').length}</div>
                        <div style={styles.statLabel}>नए ऑर्डर / New Orders</div>
                    </div>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>
                            ₹{orders.reduce((sum, o) => sum + (o.total_price || 0), 0).toFixed(0)}
                        </div>
                        <div style={styles.statLabel}>कुल बिक्री / Total Sales</div>
                    </div>
                </div>

                {/* Active Listings */}
                <div>
                    <div className="flex justify-between items-center" style={styles.sectionHeader}>
                        <h2>मेरी लिस्टिंग / My Listings</h2>
                        <button
                            onClick={() => setShowNewListingForm(!showNewListingForm)}
                            className="btn-primary"
                        >
                            + नई लिस्टिंग / New Listing
                        </button>
                    </div>

                    {showNewListingForm && (
                        <div className="card" style={styles.formCard}>
                            <h3>नई लिस्टिंग बनाएं / Create New Listing</h3>
                            <form onSubmit={handleNewListing} style={styles.form}>
                                <div className="grid grid-2">
                                    <div>
                                        <label>प्रोडक्ट / Product</label>
                                        <input name="product_name" required placeholder="गहत दाल / Gahat Dal" />
                                    </div>
                                    <div>
                                        <label>मात्रा / Quantity</label>
                                        <input name="quantity" type="number" step="0.01" required placeholder="20" />
                                    </div>
                                    <div>
                                        <label>इकाई / Unit</label>
                                        <select name="unit" required>
                                            <option value="kg">किलो / kg</option>
                                            <option value="liter">लीटर / liter</option>
                                            <option value="dozen">दर्जन / dozen</option>
                                            <option value="bag">बोरी / bag</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label>कीमत (प्रति इकाई) / Price per unit</label>
                                        <input name="final_price" type="number" step="0.01" required placeholder="85" />
                                    </div>
                                </div>
                                <div>
                                    <label>स्थान / Location</label>
                                    <input name="location_landmark" required placeholder="पोस्ट ऑफिस के पास" />
                                </div>
                                <div>
                                    <label>विवरण / Description (optional)</label>
                                    <textarea name="description" rows="3" placeholder="ताजा, इस साल की फसल"></textarea>
                                </div>
                                <div className="flex gap-md">
                                    <button type="submit" className="btn-primary">बनाएं / Create</button>
                                    <button type="button" onClick={() => setShowNewListingForm(false)} className="btn-outline">
                                        रद्द करें / Cancel
                                    </button>
                                </div>
                            </form>
                        </div>
                    )}

                    <div className="grid grid-2" style={styles.listingsGrid}>
                        {listings.map(listing => (
                            <div key={listing.id} className="card" style={styles.listingCard}>
                                <div className="flex justify-between items-center">
                                    <h3>{listing.product_name}</h3>
                                    <span className={getStatusBadgeClass(listing.status)}>
                                        {listing.status}
                                    </span>
                                </div>
                                <div style={styles.listingDetails}>
                                    <p><strong>मात्रा:</strong> {listing.quantity} {listing.unit}</p>
                                    <p><strong>कीमत:</strong> ₹{listing.final_price}/{listing.unit}</p>
                                    <p style={styles.createdAt}>
                                        {new Date(listing.created_at).toLocaleDateString('hi-IN')}
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Recent Orders */}
                <div>
                    <h2>हाल के ऑर्डर / Recent Orders</h2>
                    <div className="grid grid-2" style={styles.ordersGrid}>
                        {orders.slice(0, 6).map(order => (
                            <div key={order.id} className="card" style={styles.orderCard}>
                                <div className="flex justify-between items-center">
                                    <h4>{order.product_name}</h4>
                                    <span className={getStatusBadgeClass(order.status)}>
                                        {order.status}
                                    </span>
                                </div>
                                <p>खरीददार: {order.buyer_name}</p>
                                <p>मात्रा: {order.quantity_ordered}</p>
                                <p><strong>₹{order.total_price}</strong></p>
                                {order.confirmation_code && (
                                    <div style={styles.confirmCode}>
                                        <strong>Code:</strong> {order.confirmation_code}
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
};

const styles = {
    container: {
        minHeight: '100vh',
        background: 'var(--color-background)',
    },
    header: {
        background: 'linear-gradient(135deg, #2E7D32 0%, #1B5E20 100%)',
        color: 'white',
        padding: '1.5rem 0',
        marginBottom: '2rem',
    },
    logo: {
        fontSize: '1.5rem',
        marginBottom: '0',
    },
    subtitle: {
        fontSize: '0.875rem',
        opacity: 0.9,
    },
    main: {
        paddingBottom: '3rem',
    },
    infoPanel: {
        background: 'linear-gradient(135deg, #FF9800 0%, #E65100 100%)',
        color: 'white',
        marginBottom: '2rem',
        textAlign: 'center',
    },
    infoText: {
        fontSize: '0.875rem',
        opacity: 0.9,
    },
    statsGrid: {
        marginBottom: '2rem',
    },
    statCard: {
        textAlign: 'center',
    },
    statNumber: {
        fontSize: '2rem',
        fontWeight: '700',
        color: 'var(--color-primary)',
        marginBottom: '0.5rem',
    },
    statLabel: {
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    sectionHeader: {
        marginBottom: '1rem',
    },
    formCard: {
        marginBottom: '1.5rem',
    },
    form: {
        marginTop: '1rem',
    },
    listingsGrid: {
        marginBottom: '2rem',
    },
    listingCard: {
        borderLeft: '4px solid var(--color-primary)',
    },
    listingDetails: {
        marginTop: '1rem',
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    createdAt: {
        fontSize: '0.75rem',
        marginTop: '0.5rem',
    },
    ordersGrid: {
        marginTop: '1rem',
    },
    orderCard: {
        borderLeft: '4px solid var(--color-secondary)',
    },
    confirmCode: {
        marginTop: '0.5rem',
        padding: '0.5rem',
        background: 'var(--color-surface-dark)',
        borderRadius: 'var(--radius-sm)',
        fontSize: '0.875rem',
    },
    loadingContainer: {
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '1rem',
    },
};

export default SellerDashboard;
