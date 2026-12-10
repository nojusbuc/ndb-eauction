import { useEffect, useState } from "react";
import { Alert, Button, Descriptions, InputNumber, Space, Table, Tag } from "antd";
import { Link, useParams } from "react-router-dom";
import { api, currentUser } from "../api";
import { StatusTag, TimeLeft } from "../common";

export default function Auction() {
  const { id } = useParams();
  const [auction, setAuction] = useState(null);
  const [amount, setAmount] = useState(null);
  const [watching, setWatching] = useState(false);
  const [iBid, setIBid] = useState(false); // did I bid on this auction?
  const user = currentUser();

  function load() {
    api("/auctions/" + id).then(setAuction);
  }

  async function loadMine() {
    setWatching((await api("/watchlist")).some((a) => a._id === id));
    setIBid((await api("/me/bids")).includes(id));
  }

  // Load now and then refresh every 3 seconds so new bids from others show up
  useEffect(() => {
    load();
    if (user) loadMine();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [id]);

  // If the backend rejects the bid (e.g. "Bid must be at least 11.0"), api() shows the error popup
  async function bid() {
    await api("/auctions/" + id + "/bids", "POST", { amount });
    setAmount(null);
    setIBid(true);
    load();
  }

  async function toggleWatch() {
    await api("/watchlist/" + id, watching ? "DELETE" : "POST");
    setWatching(!watching);
  }

  if (!auction) return null;

  // Same rule as the backend (routes/bids.py): every bid must be at least price + increment
  const minBid = auction.currentPrice + auction.bidIncrement;
  const isMine = user && auction.sellerId === user._id;
  const canBid = user && auction.status === "active" && !isMine;
  const leading = user && auction.leaderId === user._id;

  const bidColumns = [
    {
      title: "Bidder",
      render: (b) => <>{b.bidderName} {user && b.bidderId === user._id && <Tag color="purple">you</Tag>}</>,
    },
    { title: "Amount", dataIndex: "amount" },
    { title: "Time", dataIndex: "createdAt", render: (t) => new Date(t).toLocaleString() },
  ];

  return (
    <>
      <h2>
        {auction.title} <StatusTag status={auction.status} /> {isMine && <Tag color="blue">Your auction</Tag>}
      </h2>

      {/* Big, colored message so it is clear in the demo who is winning */}
      {leading && <Alert type="success" showIcon title="You are the highest bidder" style={{ marginBottom: 16 }} />}
      {!leading && iBid && <Alert type="error" showIcon title="You have been outbid" style={{ marginBottom: 16 }} />}

      {auction.images.map((url) => <img key={url} src={url} height={150} />)}
      <Descriptions column={1} bordered size="small" style={{ marginBottom: 16, maxWidth: 600 }}>
        <Descriptions.Item label="Current price"><b style={{ fontSize: 18 }}>{auction.currentPrice}</b></Descriptions.Item>
        <Descriptions.Item label="Time left">
          {auction.status === "active" ? <TimeLeft endAt={auction.endAt} /> : <StatusTag status={auction.status} />}
        </Descriptions.Item>
        <Descriptions.Item label="Bid increment">{auction.bidIncrement}</Descriptions.Item>
        <Descriptions.Item label="Bids">{auction.bidCount}</Descriptions.Item>
        <Descriptions.Item label="Seller">
          <Link to={"/users/" + auction.sellerId}>{auction.sellerName || "Profile"}</Link>
        </Descriptions.Item>
        <Descriptions.Item label="Description">{auction.description}</Descriptions.Item>
        {Object.entries(auction.attributes).map(([key, value]) => (
          <Descriptions.Item key={key} label={key}>{value}</Descriptions.Item>
        ))}
      </Descriptions>

      <Space style={{ marginBottom: 16 }}>
        {canBid && (
          <>
            <InputNumber value={amount} onChange={setAmount} placeholder={"min " + minBid} style={{ width: 150 }} />
            <Button type="primary" onClick={bid}>Place bid</Button>
          </>
        )}
        {user && !isMine && (
          <Button type={watching ? "primary" : "default"} ghost={watching} onClick={toggleWatch}>
            {watching ? "★ Watching" : "☆ Watch"}
          </Button>
        )}
      </Space>

      <h3>Last bids</h3>
      <Table rowKey="createdAt" dataSource={auction.topBids} columns={bidColumns} pagination={false} size="small" />
    </>
  );
}
