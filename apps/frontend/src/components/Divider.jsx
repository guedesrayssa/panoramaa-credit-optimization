/**
 * @file Componente visual de divisória horizontal.
 *
 * Responsável por renderizar uma linha fina configurável usada para separar
 * seções de conteúdo na interface.
 */

/**
 * Renderiza uma linha divisória horizontal.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {string} [props.margin='8px 0 16px 0'] - Margem CSS aplicada à linha.
 * @param {string} [props.color='#E2E8F0'] - Cor de fundo (cor da linha).
 * @returns {JSX.Element} A divisória renderizada.
 */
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
