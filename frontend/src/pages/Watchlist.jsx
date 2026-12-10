import { useEffect, useState } from "react";
import { Button, Table } from "antd";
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
    await api(`/watchlist/${auctionId}`, "DELETE");
    load();
  }

  const columns = [
    { title: "Item", render: (_, a) => <Link to={`/auctions/${a._id}`}>{a.title}</Link> },
    { title: "Current price", dataIndex: "currentPrice" },
    { title: "Status", dataIndex: "status" },
    { title: "Ends", dataIndex: "endAt", render: (endAt) => new Date(endAt).toLocaleString() },
    { title: "", render: (_, a) => <Button onClick={() => remove(a._id)}>Remove</Button> },
  ];

  return (
    <>
      <h2>Watchlist</h2>
      <Table rowKey="_id" dataSource={auctions} columns={columns} pagination={false} />
    </>
  );
}