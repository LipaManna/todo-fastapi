import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthProvider";

const PublicRoute = ({ children }) => {
    const { isAuthenticated, loading } = useAuth();
    
    // Show loading state while checking authentication
    if (loading) {
        return (
            <div style={{ 
                display: "flex", 
                justifyContent: "center", 
                alignItems: "center", 
                height: "100vh" 
            }}>
                <div>Loading...</div>
            </div>
        );
    }
    
    // Redirect to dashboard if already authenticated
    if (isAuthenticated) {
        return <Navigate to="/dashboard" replace />;
    }
    
    // Render public content (login/signup) if not authenticated
    return children;
}

export default PublicRoute;