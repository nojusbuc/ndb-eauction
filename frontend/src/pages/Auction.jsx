import { useEffect, useState } from "react";
import { Button, Descriptions, InputNumber, Space, Table, message } from "antd";
import { Link, useParams } from "react-router-dom";
import { api, currentUser } from "../api";

export default function Auction() {
  const { id } = useParams();
  const [auction, setAuction] = useState(null);
  const [amount, setAmount] = useState(null);
  const user = currentUser();

  function load() {
    api("/auctions/" + id).then(setAuction);
  }

  // Load now and then refresh every 3 seconds so new bids from others show up
  useEffect(() => {
    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [id]);

  // If the backend rejects the bid (e.g. "Bid must be at least 11.0"), api() shows the error popup
  async function bid() {
    await api("/auctions/" + id + "/bids", "POST", { amount });
    setAmount(null);
    load();
  }

  async function watch() {
    await api("/watchlist/" + id, "POST");
    message.success("Added to watchlist");
  }

  if (!auction) return null;

  // Same rule as the backend (routes/bids.py): every bid must be at least price + increment
  const minBid = auction.currentPrice + auction.bidIncrement;
  const canBid = user && auction.status === "active" && auction.sellerId !== user._id;

  const bidColumns = [
    { title: "Bidder", dataIndex: "bidderName" },
    { title: "Amount", dataIndex: "amount" },
    { title: "Time", dataIndex: "createdAt", render: (t) => new Date(t).toLocaleString() },
  ];

  return (
    <>
      <h2>{auction.title}</h2>
      {auction.images.map((url) => <img key={url} src={url} height={150} />)}
      <Descriptions column={1}>
        <Descriptions.Item label="Description">{auction.description}</Descriptions.Item>
        <Descriptions.Item label="Current price">{auction.currentPrice}</Descriptions.Item>
        <Descriptions.Item label="Bid increment">{auction.bidIncrement}</Descriptions.Item>
        <Descriptions.Item label="Bids">{auction.bidCount}</Descriptions.Item>
        <Descriptions.Item label="Ends">{new Date(auction.endAt).toLocaleString()}</Descriptions.Item>
        <Descriptions.Item label="Status">{auction.status}</Descriptions.Item>
        <Descriptions.Item label="Seller"><Link to={"/users/" + auction.sellerId}>Profile</Link></Descriptions.Item>
        {Object.entries(auction.attributes).map(([key, value]) => (
          <Descriptions.Item key={key} label={key}>{value}</Descriptions.Item>
        ))}
      </Descriptions>

      {user && <Button onClick={watch} style={{ marginBottom: 16 }}>Watch</Button>}

      {canBid && (
        <Space>
          <InputNumber value={amount} onChange={setAmount} placeholder={"min " + minBid} style={{ width: 150 }} />
          <Button type="primary" onClick={bid}>Place bid</Button>
          {auction.leaderId === user._id && "You are the highest bidder"}
        </Space>
      )}

      <h3>Last bids</h3>
      <Table rowKey="createdAt" dataSource={auction.topBids} columns={bidColumns} pagination={false} />
    </>
  );
}
