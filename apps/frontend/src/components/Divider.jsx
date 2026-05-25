import React from 'react';

function Divider({ margin = '8px 0 16px 0', color = '#E2E8F0' }) {
  return (
    <div
      style={{
        height: '1px',
        backgroundColor: color,
        margin: margin,
        border: 'none',
        width: '100%',
      }}
    />
  );
}

export default Divider;
