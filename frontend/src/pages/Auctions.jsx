import { useEffect, useState } from "react";
import { Button, Input, Segmented, Select, Space, Table, Tag } from "antd";
import { useNavigate } from "react-router-dom";
import { api, currentUser, imageUrl } from "../api";
import { TimeLeft } from "../common";

// How a row relates to the logged-in user. Each one has a tag and a row color (see index.html).
const ROLE_TAGS = {
  mine: <Tag color="blue">Your auction</Tag>,
  leading: <Tag color="green">Leading</Tag>,
  outbid: <Tag color="red">Outbid</Tag>,
};

export default function Auctions() {
  const user = currentUser();
  const navigate = useNavigate();
  const [auctions, setAuctions] = useState([]);
  const [trending, setTrending] = useState([]);
  const [myBids, setMyBids] = useState([]); // ids of auctions I bid on
  const [watched, setWatched] = useState([]); // ids of auctions I watch
  const [categories, setCategories] = useState([]);
  const [view, setView] = useState("all");
  const [categoryId, setCategoryId] = useState(null);
  const [search, setSearch] = useState("");

  async function loadWatched() {
    setWatched((await api("/watchlist")).map((a) => a._id));
  }

  async function load() {
    setAuctions(await api("/auctions"));
    setTrending(await api("/auctions/trending"));
    if (user) {
      setMyBids(await api("/me/bids"));
      await loadWatched();
    }
  }

  // Load now and again every 10 s, so prices update and ended auctions disappear
  useEffect(() => {
    api("/categories").then(setCategories);
    load();
    const timer = setInterval(load, 10000);
    return () => clearInterval(timer);
  }, []);

  async function toggleWatch(id) {
    await api("/watchlist/" + id, watched.includes(id) ? "DELETE" : "POST");
    loadWatched();
  }

  function role(a) {
    if (!user) return null;
    if (a.sellerId === user._id) return "mine";
    if (a.leaderId === user._id) return "leading";
    if (myBids.includes(a._id)) return "outbid";
    return null;
  }

  // Pick the rows for the selected view, then apply the category and text filters
  let rows = view === "trending" ? trending : auctions;
  if (view === "bids") rows = rows.filter((a) => myBids.includes(a._id));
  if (view === "watch") rows = rows.filter((a) => watched.includes(a._id));
  if (categoryId) rows = rows.filter((a) => a.categoryId === categoryId);
  if (search) rows = rows.filter((a) => a.title.toLowerCase().includes(search.toLowerCase()));

  // "All active" for a logged-in user is split into sections, so my auctions are not mixed with the rest.
  // An auction goes into the first section it matches. Inside a section the backend order stays (ending soonest first).
  let sections = [{ title: null, rows }];
  if (view === "all" && user) {
    const groups = [
      { title: "Your bids", match: (a) => myBids.includes(a._id) },
      { title: "Watching", match: (a) => watched.includes(a._id) },
      { title: "Your auctions", match: (a) => a.sellerId === user._id },
      { title: "Other auctions", match: () => true },
    ];
    let left = rows;
    sections = groups.map((g) => {
      const inGroup = left.filter(g.match);
      left = left.filter((a) => !g.match(a));
      return { title: g.title, rows: inGroup };
    });
    sections = sections.filter((section) => section.rows.length > 0);
  }

  const views = [{ label: "All active", value: "all" }];
  if (user) {
    views.push({ label: `My bids (${auctions.filter((a) => myBids.includes(a._id)).length})`, value: "bids" });
    views.push({ label: `Watchlist (${auctions.filter((a) => watched.includes(a._id)).length})`, value: "watch" });
  }
  views.push({ label: "Most bids", value: "trending" });

  const columns = [
    {
      title: "",
      width: 56,
      render: (a) => a.images[0] && (
        <img src={imageUrl(a.images[0])} width={40} height={40} style={{ borderRadius: 6, objectFit: "cover" }} />
      ),
    },
    { title: "Title", render: (a) => <>{a.title} {ROLE_TAGS[role(a)]}</> },
    { title: "Seller", dataIndex: "sellerName", width: 190 },
    { title: "Category", width: 130, render: (a) => categories.find((c) => c._id === a.categoryId)?.name },
    { title: "Current price", dataIndex: "currentPrice", width: 130, render: (p) => <b>{p}</b> },
    { title: "Bids", dataIndex: "bidCount", width: 70 },
    { title: "Time left", width: 110, render: (a) => <TimeLeft endAt={a.endAt} /> },
  ];
  if (user) {
    columns.push({
      title: "",
      width: 140,
      render: (a) => {
        if (a.sellerId === user._id) return null;
        const isWatched = watched.includes(a._id);
        return (
          <Button
            size="small"
            type={isWatched ? "primary" : "default"}
            // stopPropagation: clicking the button must not also open the auction (the row is clickable)
            onClick={(e) => { e.stopPropagation(); toggleWatch(a._id); }}
          >
            {isWatched ? "★ Watching" : "☆ Watch"}
          </Button>
        );
      },
    });
  }

  return (
    <>
      <h2>Auctions</h2>
      <Space wrap style={{ marginBottom: 16 }}>
        <Segmented options={views} value={view} onChange={setView} />
        <Input.Search
          placeholder="Search by title"
          allowClear
          style={{ width: 220 }}
          onChange={(e) => setSearch(e.target.value)}
        />
        <Select
          placeholder="All categories"
          allowClear
          style={{ width: 180 }}
          onChange={setCategoryId}
          options={categories.map((c) => ({ value: c._id, label: c.name }))}
        />
      </Space>
      {sections.map((section) => (
        <div key={section.title || "list"} style={{ marginBottom: 24 }}>
          {section.title && <h3>{section.title} ({section.rows.length})</h3>}
          <Table
            rowKey="_id"
            dataSource={section.rows}
            columns={columns}
            tableLayout="fixed"
            // my own sections are short, so show them whole; the long list keeps its pages
            pagination={section.title && section.title !== "Other auctions" ? false : undefined}
            rowClassName={(a) => "clickable-row row-" + role(a)}
            onRow={(a) => ({ onClick: () => navigate("/auctions/" + a._id) })}
          />
        </div>
      ))}
    </>
  );
}
