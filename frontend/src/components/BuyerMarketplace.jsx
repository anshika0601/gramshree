import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { listingsAPI, ordersAPI, handleAPIError } from '../services/api';
import ProductCard from './ProductCard';

const BuyerMarketplace = () => {
    const [listings, setListings] = useState([]);
    const [cart, setCart] = useState([]);
    const [filters, setFilters] = useState({
        product: '',
        location: '',
        maxPrice: '',
    });
    const [loading, setLoading] = useState(true);
    const [showCart, setShowCart] = useState(false);
    const navigate = useNavigate();

    const userPhone = localStorage.getItem('userPhone');

    useEffect(() => {
        fetchListings();
    }, [filters]);

    const fetchListings = async () => {
        try {
            setLoading(true);
            const response = await listingsAPI.getAll({
                status: 'live',
                product: filters.product || undefined,
                location: filters.location || undefined,
                max_price: filters.maxPrice || undefined,
            });
            setListings(response.data);
        } catch (error) {
            console.error('Error fetching listings:', error);
            alert(handleAPIError(error));
        } finally {
            setLoading(false);
        }
    };

    const addToCart = (listing) => {
        const existing = cart.find(item => item.id === listing.id);
        if (existing) {
            setCart(cart.map(item =>
                item.id === listing.id
                    ? { ...item, cartQuantity: item.cartQuantity + 1 }
                    : item
            ));
        } else {
            setCart([...cart, { ...listing, cartQuantity: 1 }]);
        }
        alert('✅ कार्ट में जोड़ा गया / Added to cart!');
    };

    const removeFromCart = (listingId) => {
        setCart(cart.filter(item => item.id !== listingId));
    };

    const updateCartQuantity = (listingId, quantity) => {
        if (quantity <= 0) {
            removeFromCart(listingId);
            return;
        }
        setCart(cart.map(item =>
            item.id === listingId ? { ...item, cartQuantity: quantity } : item
        ));
    };

    const checkout = async () => {
        if (cart.length === 0) {
            alert('कार्ट खाली है / Cart is empty');
            return;
        }

        try {
            for (const item of cart) {
                await ordersAPI.create({
                    product_listing_id: item.id,
                    buyer_phone: userPhone,
                    quantity_ordered: item.cartQuantity,
                    delivery_landmark: 'To be specified',
                });
            }
            alert('✅ ऑर्डर सफल! / Order placed successfully! Seller will confirm via SMS.');
            setCart([]);
            setShowCart(false);
        } catch (error) {
            alert(handleAPIError(error));
        }
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/login');
    };

    const getTotalPrice = () => {
        return cart.reduce((sum, item) => sum + (item.final_price * item.cartQuantity), 0);
    };

    return (
        <div style={styles.container}>
            {/* Header */}
            <header style={styles.header}>
                <div className="container flex justify-between items-center">
                    <div>
                        <h1 style={styles.logo}>🌾 GramShree</h1>
                        <p style={styles.subtitle}>ग्रामीण बाजार / Rural Marketplace</p>
                    </div>
                    <div className="flex gap-md items-center">
                        <button
                            onClick={() => setShowCart(!showCart)}
                            className="btn-secondary"
                            style={styles.cartButton}
                        >
                            🛒 कार्ट ({cart.length})
                        </button>
                        <button onClick={handleLogout} className="btn-outline" style={{ color: 'white' }}>
                            बाहर जाएं
                        </button>
                    </div>
                </div>
            </header>

            <div className="container" style={styles.main}>
                {/* Filters */}
                <div className="card" style={styles.filtersCard}>
                    <h3>फ़िल्टर / Filters</h3>
                    <div className="grid grid-3" style={styles.filtersGrid}>
                        <input
                            type="text"
                            placeholder="प्रोडक्ट खोजें / Search product"
                            value={filters.product}
                            onChange={(e) => setFilters({ ...filters, product: e.target.value })}
                        />
                        <input
                            type="text"
                            placeholder="स्थान / Location"
                            value={filters.location}
                            onChange={(e) => setFilters({ ...filters, location: e.target.value })}
                        />
                        <input
                            type="number"
                            placeholder="अधिकतम कीमत / Max price"
                            value={filters.maxPrice}
                            onChange={(e) => setFilters({ ...filters, maxPrice: e.target.value })}
                        />
                    </div>
                </div>

                {/* Products Grid */}
                {loading ? (
                    <div style={styles.loadingContainer}>
                        <div className="spinner"></div>
                        <p>प्रोडक्ट लोड हो रहे हैं... / Loading products...</p>
                    </div>
                ) : (
                    <div>
                        <h2>{listings.length} प्रोडक्ट मिले / Products Found</h2>
                        <div className="grid grid-3" style={styles.productsGrid}>
                            {listings.map(listing => (
                                <ProductCard
                                    key={listing.id}
                                    listing={listing}
                                    onAddToCart={addToCart}
                                />
                            ))}
                        </div>
                    </div>
                )}
            </div>

            {/* Cart Sidebar */}
            {showCart && (
                <div style={styles.cartOverlay} onClick={() => setShowCart(false)}>
                    <div style={styles.cartSidebar} onClick={(e) => e.stopPropagation()}>
                        <div style={styles.cartHeader}>
                            <h2>मेरा कार्ट / My Cart</h2>
                            <button onClick={() => setShowCart(false)} style={styles.closeButton}>✕</button>
                        </div>

                        <div style={styles.cartItems}>
                            {cart.length === 0 ? (
                                <p style={styles.emptyCart}>कार्ट खाली है / Cart is empty</p>
                            ) : (
                                cart.map(item => (
                                    <div key={item.id} className="card" style={styles.cartItem}>
                                        <h4>{item.product_name}</h4>
                                        <p>₹{item.final_price}/{item.unit}</p>
                                        <div className="flex items-center gap-md">
                                            <button
                                                onClick={() => updateCartQuantity(item.id, item.cartQuantity - 1)}
                                                style={styles.quantityButton}
                                            >
                                                -
                                            </button>
                                            <span>{item.cartQuantity}</span>
                                            <button
                                                onClick={() => updateCartQuantity(item.id, item.cartQuantity + 1)}
                                                style={styles.quantityButton}
                                            >
                                                +
                                            </button>
                                            <button
                                                onClick={() => removeFromCart(item.id)}
                                                style={styles.removeButton}
                                            >
                                                🗑️
                                            </button>
                                        </div>
                                        <p style={styles.itemTotal}>
                                            कुल: ₹{(item.final_price * item.cartQuantity).toFixed(2)}
                                        </p>
                                    </div>
                                ))
                            )}
                        </div>

                        {cart.length > 0 && (
                            <div style={styles.cartFooter}>
                                <div style={styles.total}>
                                    <strong>कुल राशि / Total:</strong>
                                    <strong style={styles.totalPrice}>₹{getTotalPrice().toFixed(2)}</strong>
                                </div>
                                <button onClick={checkout} className="btn-primary" style={styles.checkoutButton}>
                                    ऑर्डर करें / Place Order
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

const styles = {
    container: {
        minHeight: '100vh',
        background: 'var(--color-background)',
    },
    header: {
        background: 'linear-gradient(135deg, #FF6F00 0%, #E65100 100%)',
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
    cartButton: {
        whiteSpace: 'nowrap',
    },
    main: {
        paddingBottom: '3rem',
    },
    filtersCard: {
        marginBottom: '2rem',
    },
    filtersGrid: {
        marginTop: '1rem',
    },
    productsGrid: {
        marginTop: '1rem',
    },
    loadingContainer: {
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '4rem',
        gap: '1rem',
    },
    cartOverlay: {
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: 'rgba(0, 0, 0, 0.5)',
        zIndex: 1000,
    },
    cartSidebar: {
        position: 'fixed',
        top: 0,
        right: 0,
        bottom: 0,
        width: '100%',
        maxWidth: '400px',
        background: 'var(--color-surface)',
        boxShadow: 'var(--shadow-xl)',
        display: 'flex',
        flexDirection: 'column',
    },
    cartHeader: {
        padding: '1.5rem',
        borderBottom: '1px solid var(--color-surface-dark)',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
    },
    closeButton: {
        background: 'none',
        border: 'none',
        fontSize: '1.5rem',
        cursor: 'pointer',
        padding: '0.5rem',
    },
    cartItems: {
        flex: 1,
        overflow: 'auto',
        padding: '1rem',
    },
    emptyCart: {
        textAlign: 'center',
        padding: '2rem',
        color: 'var(--color-text-secondary)',
    },
    cartItem: {
        marginBottom: '1rem',
        padding: '1rem',
    },
    quantityButton: {
        width: '32px',
        height: '32px',
        border: '2px solid var(--color-primary)',
        background: 'white',
        borderRadius: 'var(--radius-sm)',
        cursor: 'pointer',
        fontWeight: 'bold',
    },
    removeButton: {
        marginLeft: 'auto',
        background: 'none',
        border: 'none',
        cursor: 'pointer',
        fontSize: '1.25rem',
    },
    itemTotal: {
        marginTop: '0.5rem',
        fontWeight: '600',
        color: 'var(--color-primary)',
    },
    cartFooter: {
        padding: '1.5rem',
        borderTop: '1px solid var(--color-surface-dark)',
    },
    total: {
        display: 'flex',
        justifyContent: 'space-between',
        marginBottom: '1rem',
        fontSize: '1.125rem',
    },
    totalPrice: {
        color: 'var(--color-primary)',
        fontSize: '1.5rem',
    },
    checkoutButton: {
        width: '100%',
        padding: '1rem',
    },
};

export default BuyerMarketplace;
