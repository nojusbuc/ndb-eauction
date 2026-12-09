import { useEffect, useState } from "react";
import { Button, Table, message } from "antd";
import { Link } from "react-router-dom";
import { api } from "../api";

// Auctions I am watching.
export default function Watchlist() {
  const [auctions, setAuctions] = useState([]);

  async function load() {
    setAuctions(await api("/watchlist"));
  }

  useEffect(() => {
    load();
  }, []);

  async function remove(auctionId) {
    try {
      await api(`/watchlist/${auctionId}`, "DELETE");
      load();
    } catch (e) {
      message.error(e.message);
    }
  }

  const columns = [
    { title: "Item", render: (_, a) => <Link to={`/auctions/${a._id}`}>{a.title}</Link> },
    { title: "Current price", dataIndex: "currentPrice" },
    { title: "Status", dataIndex: "status" },
    { title: "Ends", dataIndex: "endAt" },
    { title: "", render: (_, a) => <Button onClick={() => remove(a._id)}>Remove</Button> },
  ];

  return <Table rowKey="_id" dataSource={auctions} columns={columns} pagination={false} />;
}