import { useEffect, useState } from "react";
import { Descriptions } from "antd";
import { useParams } from "react-router-dom";
import { api } from "../api";

export default function Auction() {
  const { id } = useParams();
  const [auction, setAuction] = useState(null);

  useEffect(() => {
    api("/auctions/" + id).then(setAuction);
  }, [id]);

  if (!auction) return null;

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
        {Object.entries(auction.attributes).map(([key, value]) => (
          <Descriptions.Item key={key} label={key}>{value}</Descriptions.Item>
        ))}
      </Descriptions>
    </>
  );
}
