import { useEffect, useState } from "react";
import { Table } from "antd";
import { api } from "../api";

// One table that loads a report endpoint; columns are taken from the keys of the first row.
function Report({ title, path }) {
  const [rows, setRows] = useState([]);

  useEffect(() => {
    api(path).then(setRows);
  }, [path]);

  const columns = rows.length ? Object.keys(rows[0]).map((k) => ({ title: k, dataIndex: k })) : [];

  return (
    <>
      <h3>{title}</h3>
      <Table rowKey={(_, i) => i} dataSource={rows} columns={columns} pagination={false} size="small" />
    </>
  );
}

export default function Reports() {
  return (
    <>
      <h2>Reports</h2>
      <Report title="New users and auctions per day" path="/reports/daily" />
      <Report title="Bids and sales value per category" path="/reports/categories" />
      <Report title="Bids by hour of day" path="/reports/bids-by-hour" />
      <Report title="Top sellers" path="/reports/top-sellers" />
      <Report title="Average start vs final price per category" path="/reports/prices" />
    </>
  );
}