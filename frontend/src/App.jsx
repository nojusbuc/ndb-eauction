import { Button, Space } from "antd";
import { Link, Route, Routes, useNavigate } from "react-router-dom";
import { api, currentUser } from "./api";
import Login from "./pages/Login";
import Auctions from "./pages/Auctions";
import Auction from "./pages/Auction";
import CreateAuction from "./pages/CreateAuction";
import MyAuctions from "./pages/MyAuctions";
import Orders from "./pages/Orders";
import Watchlist from "./pages/Watchlist";
import User from "./pages/User";
import Reports from "./pages/Reports";

export default function App() {
  const user = currentUser();
  const navigate = useNavigate();

  async function logout() {
    await api("/logout", "POST");
    localStorage.clear();
    navigate("/login");
  }

  return (
    <div style={{ padding: 24 }}>
      <Space>
        <Link to="/">Auctions</Link>
        {user && <Link to="/create">Create auction</Link>}
        {user && <Link to="/my-auctions">My auctions</Link>}
        {user && <Link to="/orders">My orders</Link>}
        {user && <Link to="/watchlist">Watchlist</Link>}
        {user && <Link to="/reports">Reports</Link>}
        {user ? (
          <>
            {user.name} <Button onClick={logout}>Logout</Button>
          </>
        ) : (
          <Link to="/login">Login</Link>
          
        )}
      </Space>

      <Routes>
        <Route path="/" element={<Auctions />} />
        <Route path="/login" element={<Login />} />
        <Route path="/auctions/:id" element={<Auction />} />
        <Route path="/create" element={<CreateAuction />} />
        <Route path="/my-auctions" element={<MyAuctions />} />
        <Route path="/orders" element={<Orders />} />
        <Route path="/watchlist" element={<Watchlist />} />
        <Route path="/users/:id" element={<User />} />
        <Route path="/reports" element={<Reports />} />
      </Routes>
    </div>
  );
}
