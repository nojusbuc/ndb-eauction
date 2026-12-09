import { useEffect, useState } from "react";
import { List, Rate } from "antd";
import { useParams } from "react-router-dom";
import { api } from "../api";

// Public profile: name, average rating and reviews written about this user.
export default function User() {
  const { id } = useParams();
  const [data, setData] = useState(null);

  useEffect(() => {
    api("/users/" + id + "/reviews").then(setData);
  }, [id]);

  if (!data) return null;

  return (
    <>
      <h2>{data.name} {data.surname}</h2>
      <p>
        Rating: <Rate disabled allowHalf value={data.ratingAvg} /> {data.ratingAvg} ({data.ratingCount} reviews)
      </p>
      <List
        dataSource={data.reviews}
        locale={{ emptyText: "No reviews yet" }}
        renderItem={(r) => (
          <List.Item>
            <div>
              <Rate disabled value={r.rating} /> <b>{r.authorName}</b>: {r.comment}
            </div>
          </List.Item>
        )}
      />
    </>
  );
}
