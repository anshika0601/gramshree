import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const Login = () => {
    const [phone, setPhone] = useState('');
    const [role, setRole] = useState('buyer');
    const navigate = useNavigate();

    const handleLogin = (e) => {
        e.preventDefault();

        if (!phone || phone.length < 10) {
            alert('कृपया सही फोन नंबर डालें / Please enter a valid phone number');
            return;
        }

        // Store in localStorage (in production, use proper authentication)
        localStorage.setItem('userPhone', phone);
        localStorage.setItem('userRole', role);

        // Navigate to appropriate dashboard
        navigate(`/${role}`);
    };

    return (
        <div style={styles.container}>
            <div style={styles.loginBox} className="card">
                <div style={styles.header}>
                    <h1 style={styles.logo}>🌾 GramShree</h1>
                    <p style={styles.tagline}>ग्रामीण व्यापार के लिए आपका साथी</p>
                    <p style={styles.subtitle}>Your Rural Commerce Partner</p>
                </div>

                <form onSubmit={handleLogin} style={styles.form}>
                    <div style={styles.inputGroup}>
                        <label style={styles.label}>
                            फोन नंबर / Phone Number
                        </label>
                        <input
                            type="tel"
                            value={phone}
                            onChange={(e) => setPhone(e.target.value)}
                            placeholder="+91 98765 43210"
                            style={styles.input}
                            required
                        />
                    </div>

                    <div style={styles.inputGroup}>
                        <label style={styles.label}>
                            आप कौन हैं? / Who are you?
                        </label>
                        <div style={styles.roleSelector}>
                            <button
                                type="button"
                                className={role === 'seller' ? 'btn-primary' : 'btn-outline'}
                                onClick={() => setRole('seller')}
                                style={styles.roleButton}
                            >
                                🌾 किसान/विक्रेता<br />
                                <small>Seller</small>
                            </button>

                            <button
                                type="button"
                                className={role === 'buyer' ? 'btn-primary' : 'btn-outline'}
                                onClick={() => setRole('buyer')}
                                style={styles.roleButton}
                            >
                                🛒 खरीददार<br />
                                <small>Buyer</small>
                            </button>

                            <button
                                type="button"
                                className={role === 'logistics' ? 'btn-primary' : 'btn-outline'}
                                onClick={() => setRole('logistics')}
                                style={styles.roleButton}
                            >
                                🚚 ड्राइवर<br />
                                <small>Driver</small>
                            </button>
                        </div>
                    </div>

                    <button type="submit" className="btn-primary" style={styles.submitButton}>
                        शुरू करें / Get Started
                    </button>
                </form>

                <div style={styles.infoBox}>
                    <p style={styles.infoText}>
                        📞 बिना इंटरनेट के? फोन करें: <strong>1800-XXX-XXXX</strong>
                    </p>
                    <p style={styles.infoText}>
                        No internet? Call us to list your products!
                    </p>
                </div>
            </div>
        </div>
    );
};

const styles = {
    container: {
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #2E7D32 0%, #1B5E20 100%)',
        padding: '1rem',
    },
    loginBox: {
        width: '100%',
        maxWidth: '500px',
        padding: '2rem',
    },
    header: {
        textAlign: 'center',
        marginBottom: '2rem',
    },
    logo: {
        fontSize: '2.5rem',
        marginBottom: '0.5rem',
        background: 'linear-gradient(135deg, #2E7D32, #FF6F00)',
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
    },
    tagline: {
        fontSize: '1.125rem',
        fontWeight: '500',
        color: 'var(--color-text-primary)',
        marginBottom: '0.25rem',
    },
    subtitle: {
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    form: {
        marginBottom: '1.5rem',
    },
    inputGroup: {
        marginBottom: '1.5rem',
    },
    label: {
        display: 'block',
        fontSize: '0.875rem',
        fontWeight: '500',
        marginBottom: '0.5rem',
        color: 'var(--color-text-primary)',
    },
    input: {
        fontSize: '1rem',
    },
    roleSelector: {
        display: 'grid',
        gridTemplateColumns: 'repeat(3, 1fr)',
        gap: '0.75rem',
    },
    roleButton: {
        padding: '1rem 0.5rem',
        fontSize: '0.875rem',
        textAlign: 'center',
    },
    submitButton: {
        width: '100%',
        padding: '1rem',
        fontSize: '1.125rem',
        fontWeight: '600',
    },
    infoBox: {
        background: 'var(--color-surface-dark)',
        padding: '1rem',
        borderRadius: 'var(--radius-md)',
        textAlign: 'center',
    },
    infoText: {
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
        marginBottom: '0.25rem',
    },
};

export default Login;
